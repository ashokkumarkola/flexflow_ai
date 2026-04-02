import json
from app.nodes.base_node import BaseNode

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