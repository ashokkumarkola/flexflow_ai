import json
from app.nodes.base_node import BaseNode
from app.llm.open_router import call_llm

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