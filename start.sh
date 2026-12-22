#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"
mode="${1:-dev}"
if [[ "$mode" != "dev" && "$mode" != "--local" ]]; then
  echo "Usage: ./start.sh [--local]" >&2
  exit 2
fi

# Only stop services launched by this script.
children=()
cleanup() {
  if (( ${#children[@]} )); then
    kill "${children[@]}" 2>/dev/null || true
  fi
}
trap cleanup EXIT
trap 'exit 130' INT TERM

if [[ "$mode" == "--local" && ! -f frontend/dist/index.html ]]; then
  (cd frontend && npm run build)
fi
echo "Starting Quill at http://127.0.0.1:8000"
backend/.venv/bin/python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000 &
backend_pid=$!
children+=("$backend_pid")
if [[ "$mode" == "dev" ]]; then
  (cd frontend && exec node node_modules/vite/bin/vite.js --host 127.0.0.1 --port 5173 --strictPort) &
  children+=("$!")
fi
wait "$backend_pid"
