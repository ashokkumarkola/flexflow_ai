#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────
# FlexFlow.AI — Start Script
# Usage: bash start.sh
# ─────────────────────────────────────────────────────────────

set -e

# ── 1. Check for API key ──────────────────────────────────────
if [ -z "$OPENROUTER_API_KEY" ]; then
  if [ -f .env ]; then
    export $(grep -v '^#' .env | xargs)
  fi
fi

if [ -z "$OPENROUTER_API_KEY" ]; then
  echo ""
  echo "  ⚠️  OPENROUTER_API_KEY is not set."
  echo ""
  echo "  Option 1 — export it directly:"
  echo "    export OPENROUTER_API_KEY=sk-or-..."
  echo ""
  echo "  Option 2 — create a .env file:"
  echo "    echo 'OPENROUTER_API_KEY=sk-or-...' > .env"
  echo ""
  echo "  Get a free key at: https://openrouter.ai"
  echo ""
  exit 1
fi

# ── 2. Install dependencies ───────────────────────────────────
echo "📦 Installing dependencies..."
pip install -r requirements.txt -q

# ── 3. Start server ───────────────────────────────────────────
echo ""
echo "  ⚡ FlexFlow.AI starting..."
echo "  🌐 Open: http://localhost:8000"
echo ""

uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload