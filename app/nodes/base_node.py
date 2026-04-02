

class BaseNode:
    """All nodes inherit from this. Contract: receive dict → return dict."""
    async def execute(self, data: dict) -> dict:
        return data
