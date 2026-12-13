#!/usr/bin/env bash
# Runs Agent A, then Agent B in a completely separate process.
# Agent B only knows what Agent A did because Geniffy remembers it.
set -uo pipefail
cd "$(dirname "$0")"

INCOMING_SPACE="${GENIFFY_SPACE:-}"
if [ -f .env ]; then
  set -a
  . ./.env
  set +a
fi
if [ -n "$INCOMING_SPACE" ]; then
  export GENIFFY_SPACE="$INCOMING_SPACE"
fi

export GENIFFY_SPACE="${GENIFFY_SPACE:-ps05_demo_$(date +%s)}"
echo "Geniffy space for this run: $GENIFFY_SPACE"
echo

python3 agent.py --agent A || true
echo
python3 agent.py --agent B
