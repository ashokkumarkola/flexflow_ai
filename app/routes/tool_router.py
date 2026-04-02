import os
import json

from fastapi import APIRouter, HTTPException

from app.generators.enhance_prompt import enhance_prompt
from app.generators.generate_blueprint import generate_blueprint
from app.validators.validate_blueprint import validate_blueprint
from app.executor.executor import executor
from app.schemas.tool import RunRequest,BuildRequest

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_URL     = "https://openrouter.ai/api/v1/chat/completions"
MODEL              = "openai/gpt-4o-mini"

router = APIRouter(
    # prefix="tool"
)

tools = []

@router.post("/build-tool")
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


@router.post("/run-tool")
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


@router.get("/tool/{tool_name}")
async def get_tool(tool_name: str):
    """Return the stored blueprint for a given tool name."""
    bp = tools.get(tool_name)
    if not bp:
        raise HTTPException(status_code=404, detail=f"Tool '{tool_name}' not found.")
    return bp


@router.get("/tools")
async def list_tools():
    """List all tool names currently stored in memory."""
    return {"tools": list(tools.keys())}


@router.get("/health")
async def health():
    return {"status": "ok", "tools_loaded": len(tools)}