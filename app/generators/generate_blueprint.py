import re
import json
from app.llm.open_router import call_llm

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