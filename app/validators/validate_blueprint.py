def validate_blueprint(bp: dict) -> dict:
    """
    Ensure the blueprint has all required fields and a valid pipeline order.
    Auto-repairs common issues rather than failing hard.
    """
    # Ensure required top-level keys exist
    bp.setdefault("tool_name", "unnamed_tool")
    bp.setdefault("description", "")
    bp.setdefault("pipeline", [])
    bp.setdefault("input_schema", {})

    pipeline = bp["pipeline"]

    # Ensure input is first
    if not pipeline or pipeline[0] != "input":
        pipeline.insert(0, "input")

    # Ensure output is last
    if pipeline[-1] != "output":
        pipeline.append("output")

    # Ensure llm exists
    if "llm" not in pipeline:
        idx = pipeline.index("output")
        pipeline.insert(idx, "llm")

    # Ensure context exists before llm
    if "context" not in pipeline:
        idx = pipeline.index("llm")
        pipeline.insert(idx, "context")

    bp["pipeline"] = pipeline

    # Build a fallback context_template if missing
    if "context_template" not in bp or not bp["context_template"]:
        fields_placeholder = " ".join(f"{{{k}}}" for k in bp["input_schema"])
        bp["context_template"] = f"Process the following input and provide a helpful response: {fields_placeholder}"

    return bp