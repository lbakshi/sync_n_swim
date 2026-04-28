#!/bin/bash
# Wrapper for LaunchAgent — runs sync when SWIM PRO is mounted
# Retries a few times to handle mount-in-progress timing

MOUNT="/Volumes/SWIM PRO"
LOCKFILE="/tmp/sync-n-swim.lock"

notify() {
    osascript -e "display notification \"$1\" with title \"sync_n_swim\" sound name \"Submarine\""
}

# Retry up to 3 times with increasing delays
for i in 3 5 10; do
    sleep "$i"
    if mountpoint -q "$MOUNT" 2>/dev/null || [ -d "$MOUNT" ] && ls "$MOUNT"/*.mp3 >/dev/null 2>&1 || [ -d "$MOUNT/System Volume Information" ]; then
        # Avoid duplicate runs
        if [ -f "$LOCKFILE" ]; then
            echo "$(date): Sync already running, skipping."
            exit 0
        fi
        trap 'rm -f "$LOCKFILE"' EXIT
        touch "$LOCKFILE"

        notify "Shokz detected — syncing playlist..."
        echo "$(date): SWIM PRO detected, starting sync..."
        cd /Users/lucky/Code/hardware/sync_n_swim
        OUTPUT=$(/Users/lucky/Code/hardware/sync_n_swim/.venv/bin/sync_n_swim sync 2>&1)
        echo "$OUTPUT"
        echo "$(date): Sync finished."

        # Parse results for notification
        DOWNLOADED=$(echo "$OUTPUT" | grep -oP 'Downloaded: \K\d+' || echo "0")
        DELETED=$(echo "$OUTPUT" | grep -oP 'To delete:\s+\K\d+' || echo "0")
        FAILED=$(echo "$OUTPUT" | grep -oP 'Failed:\s+\K\d+' || echo "0")

        if echo "$OUTPUT" | grep -q "Already in sync"; then
            notify "Already in sync ✓"
        elif [ "$FAILED" != "0" ] && [ "$FAILED" != "" ]; then
            notify "Synced ($DOWNLOADED downloaded, $FAILED failed)"
        else
            notify "Sync complete — $DOWNLOADED song(s) downloaded ✓"
        fi
        exit 0
    fi
done

echo "$(date): SWIM PRO not mounted after retries, skipping."
