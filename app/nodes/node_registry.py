from app.nodes import BaseNode, InputNode, ContextNode, LLMNode, ConditionNode, OutputNode


NODE_REGISTRY: dict[str, BaseNode] = {
    "input":     InputNode(),
    "context":   ContextNode(),
    "llm":       LLMNode(),
    "condition": ConditionNode(),
    "output":    OutputNode(),
}
