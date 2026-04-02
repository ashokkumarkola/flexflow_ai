"""
FlexFlow.AI — Backend
FastAPI + Execution Engine + Node System + OpenRouter Integration
"""

import os
import json
import re
import requests
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Any

# ──────────────────────────────────────────────────────────────────────────────
# App Setup
# ──────────────────────────────────────────────────────────────────────────────

app = FastAPI(title="FlexFlow.AI", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ──────────────────────────────────────────────────────────────────────────────
# Config
# ──────────────────────────────────────────────────────────────────────────────

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_URL     = "https://openrouter.ai/api/v1/chat/completions"
MODEL              = "openai/gpt-4o-mini"

# In-memory store  →  { tool_name: blueprint_dict }
tools: dict[str, dict] = {}


# ──────────────────────────────────────────────────────────────────────────────
# LLM Helper
# ──────────────────────────────────────────────────────────────────────────────

def call_llm(messages: list[dict], max_tokens: int = 1000) -> str:
    """Send messages to OpenRouter and return the assistant reply as a string."""
    if not OPENROUTER_API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is not set. Export it before starting the server.")

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:8000",
        "X-Title": "FlexFlow.AI",
    }
    payload = {
        "model": MODEL,
        "messages": messages,
        "max_tokens": max_tokens,
    }
    resp = requests.post(OPENROUTER_URL, headers=headers, json=payload, timeout=45)
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"].strip()


# ──────────────────────────────────────────────────────────────────────────────
# AI Layer  —  Prompt Enhancer · Blueprint Generator · Validator
# ──────────────────────────────────────────────────────────────────────────────

def enhance_prompt(user_prompt: str) -> str:
    """Rewrite the user prompt into a structured tool description."""
    messages = [
        {
            "role": "system",
            "content": (
                "You are a tool architect for an AI pipeline builder. "
                "Rewrite the user's idea into a clear, structured 2-3 sentence description of a tool. "
                "Identify: what inputs are needed, what processing happens, and what the output should be. "
                "Be specific and concise."
            ),
        },
        {"role": "user", "content": user_prompt},
    ]
    return call_llm(messages, max_tokens=250)


def generate_blueprint(enhanced_prompt: str) -> dict:
    """Call LLM to produce a JSON tool blueprint from the enhanced prompt."""
    messages = [
        {
            "role": "system",
            "content": (
                "You are a JSON blueprint generator for FlexFlow.AI.\n\n"
                "AVAILABLE PIPELINE NODES (you may only use these):\n"
                "  input     — accepts user input fields\n"
                "  context   — builds the LLM prompt from inputs\n"
                "  llm       — calls the LLM and gets a response\n"
                "  condition — applies simple logic / flags on the LLM output\n"
                "  output    — formats and returns the final result\n\n"
                "STRICT RULES:\n"
                "  1. pipeline MUST start with 'input' and end with 'output'\n"
                "  2. pipeline MUST include 'llm'\n"
                "  3. pipeline MUST include 'context' before 'llm'\n"
                "  4. tool_name must be snake_case (e.g. email_generator)\n"
                "  5. input_schema keys are the field names the user will fill in\n"
                "  6. context_template uses {field_name} placeholders matching input_schema\n\n"
                "Return ONLY raw valid JSON. No markdown fences. No explanation.\n\n"
                "EXAMPLE:\n"
                "{\n"
                '  "tool_name": "email_generator",\n'
                '  "description": "Generates professional emails based on recipient and topic.",\n'
                '  "pipeline": ["input", "context", "llm", "output"],\n'
                '  "input_schema": {\n'
                '    "recipient_name": "string",\n'
                '    "topic": "string",\n'
                '    "tone": "string"\n'
                "  },\n"
                '  "context_template": "Write a professional email to {recipient_name} about {topic}. Tone: {tone}. Be clear and concise."\n'
                "}"
            ),
        },
        {"role": "user", "content": enhanced_prompt},
    ]
    raw = call_llm(messages, max_tokens=600)

    # Strip markdown fences if the model wraps in ```json ... ```
    raw = re.sub(r"^```(?:json)?", "", raw.strip(), flags=re.MULTILINE)
    raw = re.sub(r"```$", "", raw.strip(), flags=re.MULTILINE)
    raw = raw.strip()

    return json.loads(raw)


def validate_blueprint(bp: dict) -> dict:
    """
    Ensure the blueprint has all required fields and a valid pipeline order.
    Auto-repairs common issues rather than failing hard.
    """
    # Ensure required top-level keys exist
    bp.setdefault("tool_name", "unnamed_tool")
    bp.setdefault("description", "")
    bp.setdefault("pipeline", [])
    bp.setdefault("input_schema", {})

    pipeline = bp["pipeline"]

    # Ensure input is first
    if not pipeline or pipeline[0] != "input":
        pipeline.insert(0, "input")

    # Ensure output is last
    if pipeline[-1] != "output":
        pipeline.append("output")

    # Ensure llm exists
    if "llm" not in pipeline:
        idx = pipeline.index("output")
        pipeline.insert(idx, "llm")

    # Ensure context exists before llm
    if "context" not in pipeline:
        idx = pipeline.index("llm")
        pipeline.insert(idx, "context")

    bp["pipeline"] = pipeline

    # Build a fallback context_template if missing
    if "context_template" not in bp or not bp["context_template"]:
        fields_placeholder = " ".join(f"{{{k}}}" for k in bp["input_schema"])
        bp["context_template"] = f"Process the following input and provide a helpful response: {fields_placeholder}"

    return bp


# ──────────────────────────────────────────────────────────────────────────────
# Node System
# ──────────────────────────────────────────────────────────────────────────────

class BaseNode:
    """All nodes inherit from this. Contract: receive dict → return dict."""
    async def execute(self, data: dict) -> dict:
        return data


class InputNode(BaseNode):
    """Wraps raw user input into the pipeline data envelope."""
    async def execute(self, data: dict) -> dict:
        data.setdefault("_node_log", [])
        data["_node_log"].append("input")
        # Expose raw input under a stable key
        data["_raw_input"] = data.get("input_data", {})
        return data


class ContextNode(BaseNode):
    """Builds the LLM prompt by filling the context_template with input values."""
    async def execute(self, data: dict) -> dict:
        data["_node_log"].append("context")
        template = data.get("context_template", "Help with: {input}")
        raw      = data.get("_raw_input", {})
        try:
            prompt = template.format(**raw)
        except KeyError:
            # Fallback: append raw input as JSON if template keys don't match
            prompt = template + "\n\nProvided input:\n" + json.dumps(raw, indent=2)
        data["_prompt"] = prompt
        return data


class LLMNode(BaseNode):
    """Calls OpenRouter with the assembled prompt and stores the response."""
    async def execute(self, data: dict) -> dict:
        data["_node_log"].append("llm")
        prompt = data.get("_prompt", "Please say hello.")
        messages = [
            {
                "role": "system",
                "content": "You are a highly capable AI assistant. Provide clear, well-structured, and useful responses.",
            },
            {"role": "user", "content": prompt},
        ]
        data["_llm_output"] = call_llm(messages, max_tokens=900)
        return data


class ConditionNode(BaseNode):
    """Runs lightweight analysis / flagging on the LLM output."""
    async def execute(self, data: dict) -> dict:
        data["_node_log"].append("condition")
        text = data.get("_llm_output", "")
        lower = text.lower()
        data["_flags"] = {
            "is_urgent":   any(w in lower for w in ["urgent", "asap", "immediately", "critical"]),
            "is_positive": any(w in lower for w in ["great", "excellent", "good", "well", "success"]),
            "is_question": text.rstrip().endswith("?"),
            "word_count":  len(text.split()),
            "char_count":  len(text),
        }
        return data


class OutputNode(BaseNode):
    """Packages the final result into a clean response envelope."""
    async def execute(self, data: dict) -> dict:
        data["_node_log"].append("output")
        data["_final_output"] = {
            "result":         data.get("_llm_output", ""),
            "flags":          data.get("_flags", {}),
            "nodes_executed": data.get("_node_log", []),
        }
        return data


# ──────────────────────────────────────────────────────────────────────────────
# Node Registry  —  add new nodes here to extend the system
# ──────────────────────────────────────────────────────────────────────────────

NODE_REGISTRY: dict[str, BaseNode] = {
    "input":     InputNode(),
    "context":   ContextNode(),
    "llm":       LLMNode(),
    "condition": ConditionNode(),
    "output":    OutputNode(),
}


# ──────────────────────────────────────────────────────────────────────────────
# Executor
# ──────────────────────────────────────────────────────────────────────────────

class Executor:
    """Runs a pipeline sequentially, passing the data dict between nodes."""

    def __init__(self, registry: dict[str, BaseNode]):
        self.registry = registry

    async def run(self, pipeline: list[str], data: dict) -> dict:
        for node_name in pipeline:
            node = self.registry.get(node_name)
            if node is None:
                raise ValueError(
                    f"Unknown node '{node_name}'. "
                    f"Available: {list(self.registry.keys())}"
                )
            data = await node.execute(data)
        return data


executor = Executor(NODE_REGISTRY)


# ──────────────────────────────────────────────────────────────────────────────
# Request / Response Models
# ──────────────────────────────────────────────────────────────────────────────

class BuildRequest(BaseModel):
    prompt: str

class RunRequest(BaseModel):
    tool_name:  str
    input_data: dict[str, Any]


# ──────────────────────────────────────────────────────────────────────────────
# API Routes
# ──────────────────────────────────────────────────────────────────────────────

@app.post("/build-tool")
async def build_tool(req: BuildRequest):
    """
    1. Enhance the user prompt
    2. Generate a JSON blueprint via LLM
    3. Validate + repair the blueprint
    4. Store in memory
    5. Return blueprint to frontend
    """
    if not OPENROUTER_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="OPENROUTER_API_KEY is not set. Set it with: export OPENROUTER_API_KEY=your-key"
        )
    try:
        enhanced  = enhance_prompt(req.prompt)
        blueprint = generate_blueprint(enhanced)
        blueprint = validate_blueprint(blueprint)
        tools[blueprint["tool_name"]] = blueprint
        return {"tool_name": blueprint["tool_name"], "blueprint": blueprint}
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=500, detail=f"Blueprint JSON parse error: {exc}")
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/run-tool")
async def run_tool(req: RunRequest):
    """
    Load the stored blueprint, execute the pipeline with user input,
    and return the final output.
    """
    blueprint = tools.get(req.tool_name)
    if not blueprint:
        raise HTTPException(status_code=404, detail=f"Tool '{req.tool_name}' not found. Build it first.")

    data = {
        "input_data":       req.input_data,
        "context_template": blueprint.get("context_template", ""),
        "tool_name":        req.tool_name,
    }
    try:
        result = await executor.run(blueprint["pipeline"], data)
        return {"result": result["_final_output"]}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/tool/{tool_name}")
async def get_tool(tool_name: str):
    """Return the stored blueprint for a given tool name."""
    bp = tools.get(tool_name)
    if not bp:
        raise HTTPException(status_code=404, detail=f"Tool '{tool_name}' not found.")
    return bp


@app.get("/tools")
async def list_tools():
    """List all tool names currently stored in memory."""
    return {"tools": list(tools.keys())}


@app.get("/health")
async def health():
    return {"status": "ok", "tools_loaded": len(tools)}


# ──────────────────────────────────────────────────────────────────────────────
# Serve Static Frontend
# ──────────────────────────────────────────────────────────────────────────────

app.mount("/static", StaticFiles(directory="app/static"), name="static")

@app.get("/")
async def serve_frontend():
    return FileResponse("app/static/index.html")