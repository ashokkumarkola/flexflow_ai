from app.nodes.base_node import BaseNode

class InputNode(BaseNode):
    """Wraps raw user input into the pipeline data envelope."""
    async def execute(self, data: dict) -> dict:
        data.setdefault("_node_log", [])
        data["_node_log"].append("input")
        # Expose raw input under a stable key
        data["_raw_input"] = data.get("input_data", {})
        return data
