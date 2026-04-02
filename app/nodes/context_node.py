import json
from app.nodes.base_node import BaseNode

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