# ⚡ FlexFlow.AI — AI Tool Builder Platform

An AI-powered runtime tool builder. Describe any tool in plain English → get a
visual pipeline → execute it → see the output. No code generation — this is a
live execution engine.

---

## 📁 Project Structure

```
flexflow-ai/
├── main.py              ← FastAPI backend + execution engine + all nodes
├── requirements.txt     ← Python dependencies
├── start.sh             ← One-command startup script
├── .env.example         ← Copy to .env and add your API key
├── README.md
└── static/
    └── index.html       ← Complete frontend (HTML + CSS + JS, no build step)
```

---

## 🚀 Quick Start

### Step 1 — Get an OpenRouter API key (free)

Sign up at **https://openrouter.ai** → copy your key.

### Step 2 — Add your key

**Option A — environment variable:**

```bash
export OPENROUTER_API_KEY=sk-or-your-key-here
```

**Option B — .env file (recommended):**

```bash
cp .env.example .env
# Edit .env and replace "your-key-here" with your actual key
```

### Step 3 — Install & run

```bash
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Or use the start script:

```bash
bash start.sh
```

### Step 4 — Open the UI

Navigate to **http://localhost:8000**

---

## 🎯 How to Use

1. **Type a description** in the bottom prompt bar
   - `"Create an email generator for parents"`
   - `"Build a product description writer"`
   - `"Make a customer support reply tool"`
   - `"Create a resume summary generator"`

2. **Click ⚡ Build** — the AI generates a JSON blueprint, nodes appear on canvas

3. **Fill in the input fields** in the left panel

4. **Click ▶ Run Tool** — watch nodes animate and see the output

5. **Click `{ } Blueprint`** to inspect the raw JSON pipeline

---

## 🏗️ Architecture

```
User Prompt
     │
     ▼
┌────────────────────────────────────────┐
│            AI Layer (OpenRouter)       │
│  enhance_prompt() → structured desc   │
│  generate_blueprint() → JSON          │
│  validate_blueprint() → auto-repair   │
└────────────────┬───────────────────────┘
                 │
                 ▼  Blueprint stored in tools{}
┌────────────────────────────────────────┐
│           Execution Engine             │
│                                        │
│  Node Registry:                        │
│    input → context → llm → output     │
│         (optional: condition)          │
│                                        │
│  Executor: runs nodes sequentially,   │
│  each node reads+modifies the data    │
│  dict and passes it forward           │
└────────────────┬───────────────────────┘
                 │
                 ▼
            Result → Frontend
```

---

## 🔌 API Reference

| Method | Endpoint       | Description                            |
| ------ | -------------- | -------------------------------------- |
| POST   | `/build-tool`  | Generate tool blueprint from prompt    |
| POST   | `/run-tool`    | Execute a built tool with inputs       |
| GET    | `/tool/{name}` | Retrieve a stored tool blueprint       |
| GET    | `/tools`       | List all tool names in memory          |
| GET    | `/health`      | Health check                           |
| GET    | `/docs`        | Interactive API docs (FastAPI Swagger) |

### POST /build-tool

```json
Request:  { "prompt": "Create an email generator" }

Response: {
  "tool_name": "email_generator",
  "blueprint": {
    "tool_name": "email_generator",
    "description": "...",
    "pipeline": ["input", "context", "llm", "output"],
    "input_schema": { "recipient_name": "string", "topic": "string" },
    "context_template": "Write a professional email to {recipient_name} about {topic}."
  }
}
```

### POST /run-tool

```json
Request:  {
  "tool_name": "email_generator",
  "input_data": { "recipient_name": "Alice", "topic": "school fees" }
}

Response: {
  "result": {
    "result": "Dear Alice, I hope this message...",
    "flags": { "is_urgent": false, "word_count": 87 },
    "nodes_executed": ["input", "context", "llm", "output"]
  }
}
```

---

## 🧩 Node System

Each node follows this contract:

```python
class BaseNode:
    async def execute(self, data: dict) -> dict:
        return data
```

| Node        | Colour | Responsibility                            |
| ----------- | ------ | ----------------------------------------- |
| `input`     | Blue   | Wraps user inputs into data envelope      |
| `context`   | Violet | Fills context_template with input values  |
| `llm`       | Amber  | Calls OpenRouter, stores response         |
| `condition` | Orange | Flags output (urgency, sentiment, length) |
| `output`    | Green  | Packages final result                     |

### Adding a Custom Node

```python
# in main.py

class ValidatorNode(BaseNode):
    async def execute(self, data: dict) -> dict:
        data["_node_log"].append("validator")
        output = data.get("_llm_output", "")
        data["_validated"] = len(output) > 10
        return data

NODE_REGISTRY["validator"] = ValidatorNode()
```

Then the AI can include `"validator"` in any pipeline automatically.

---

## ⚠️ Notes

- **No database** — tools are stored in memory. They reset when the server restarts.
- **No auth** — this is a hackathon/demo build.
- **Model** — uses `openai/gpt-4o-mini` via OpenRouter (cost-effective, fast).
- **Swagger UI** — visit `http://localhost:8000/docs` for interactive API testing.
