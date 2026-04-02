import json
from app.nodes.base_node import BaseNode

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