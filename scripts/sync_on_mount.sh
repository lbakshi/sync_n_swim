#!/bin/bash
# Wrapper for LaunchAgent — runs sync when SWIM PRO is mounted

sleep 5  # Wait for mount to stabilize

if [ -d "/Volumes/SWIM PRO" ]; then
    echo "$(date): SWIM PRO detected, starting sync..."
    cd /Users/lucky/Code/hardware/sync_n_swim
    /Users/lucky/Code/hardware/sync_n_swim/.venv/bin/sync_n_swim sync 2>&1
    echo "$(date): Sync finished."
else
    echo "$(date): SWIM PRO not mounted, skipping."
fi
