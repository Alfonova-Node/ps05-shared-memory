#!/usr/bin/env bash
# Runs the demo and saves the terminal output for the video / README.
# Record the terminal while this runs (OBS, phone, or any screen recorder).
set -uo pipefail
cd "$(dirname "$0")"

export GENIFFY_SPACE="${GENIFFY_SPACE:-ps05_video_$(date +%s)}"
echo "Recording demo in Geniffy space: $GENIFFY_SPACE"
echo
./run_demo.sh 2>&1 | tee demo_output.txt
