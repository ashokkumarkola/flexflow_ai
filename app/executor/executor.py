from app.nodes.base_node import BaseNode
from app.nodes.node_registry import NODE_REGISTRY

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