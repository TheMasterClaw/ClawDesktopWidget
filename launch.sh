#!/bin/bash
# 🐾 MasterClaw Desktop Assistant Launcher

cd ~/.openclaw/masterclaw-desktop

# Check if already running
if pgrep -f "masterclaw_v3.py" > /dev/null; then
    echo "MasterClaw is already running!"
    exit 1
fi

# Ensure display is set
export DISPLAY=:0

# Start the assistant
python3 masterclaw_v3.py &

echo "🐾 MasterClaw Desktop Assistant started!"
echo "Floating UI should appear on your screen."
