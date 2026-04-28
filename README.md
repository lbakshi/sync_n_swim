# sync_n_swim

Sync a Spotify playlist to a Shokz OpenSwim Pro headset as MP3 files. Automatically downloads new songs via YouTube (using yt-dlp) and removes tracks no longer in the playlist.

## How it works

1. Reads your Spotify playlist to get the current track list
2. Scans the device for existing synced tracks (identified by Spotify track ID in filename)
3. Deletes tracks that were removed from the playlist
4. Downloads missing tracks by searching YouTube and converting to MP3
5. Optionally auto-triggers when you plug in the headset (macOS)

## Prerequisites

- Python 3.11+
- [ffmpeg](https://ffmpeg.org/) — `brew install ffmpeg`

## Setup

### 1. Spotify Developer App

1. Go to [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
2. Click **Create App**
3. Name it anything (e.g. "sync_n_swim")
4. Set **Redirect URI** to `http://127.0.0.1:8888/callback`
5. Check **Web API**
6. Copy the **Client ID**

### 2. Find your Playlist ID

Open the playlist in Spotify → **Share** → **Copy link**

The URL looks like: `https://open.spotify.com/playlist/37i9dQZF1DXcBWIGoYBM5M?si=...`

The playlist ID is: `37i9dQZF1DXcBWIGoYBM5M`

### 3. Install

```bash
git clone https://github.com/lbakshi/sync_n_swim.git
cd sync_n_swim
python3 -m venv .venv
.venv/bin/pip install -e .
```

### 4. Configure

```bash
.venv/bin/sync_n_swim setup
```

Prompts for your Client ID and Playlist ID, saving them to `~/.config/sync_n_swim/.env`.

### 5. Authenticate

```bash
.venv/bin/sync_n_swim auth
```

Opens your browser for Spotify login. The token is cached for future use.

## Usage

```bash
# Preview what would change
.venv/bin/sync_n_swim sync --dry-run

# Sync playlist to device
.venv/bin/sync_n_swim sync

# Check device and playlist status
.venv/bin/sync_n_swim status
```

## Auto-sync on connect (macOS)

Install a LaunchAgent that automatically syncs when the headset is plugged in:

```bash
.venv/bin/sync_n_swim install
```

This generates a wrapper script and LaunchAgent plist with the correct paths for your machine, installs it, and starts watching for the device. You'll get macOS notifications when syncing starts and finishes.

Logs: `/tmp/sync-n-swim.log`

To unload:
```bash
launchctl unload ~/Library/LaunchAgents/com.sync-n-swim.plist
```

## File naming

Files on the device are named: `{spotify_track_id} - {artist} - {title}.mp3`

The Spotify track ID prefix is how sync_n_swim identifies which songs are already on the device.

## Configuration

Config lives at `~/.config/sync_n_swim/.env`:

```
SPOTIPY_CLIENT_ID=your_client_id
SPOTIFY_PLAYLIST_ID=your_playlist_id
SWIM_PRO_MOUNT=/Volumes/SWIM PRO
MP3_BITRATE=192
```

`SWIM_PRO_MOUNT` can be changed if your device mounts at a different path.
