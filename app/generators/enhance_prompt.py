from app.llm.open_router import call_llm

def enhance_prompt(user_prompt: str) -> str:
    """Rewrite the user prompt into a structured tool description."""
    messages = [
        {
            "role": "system",
            "content": (
                "You are a tool architect for an AI pipeline builder. "
                "Rewrite the user's idea into a clear, structured 2-3 sentence description of a tool. "
                "Identify: what inputs are needed, what processing happens, and what the output should be. "
                "Be specific and concise."
            ),
        },
        {"role": "user", "content": user_prompt},
    ]
    return call_llm(messages, max_tokens=250)