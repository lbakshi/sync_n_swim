import argparse
import sys
from pathlib import Path

from sync_n_swim.config import CONFIG_DIR, ENV_FILE, ensure_config_dir


def cmd_sync(args):
    from sync_n_swim.config import load_config
    from sync_n_swim.sync import sync

    config = load_config()
    sync(
        playlist_id=config["SPOTIFY_PLAYLIST_ID"],
        device_path=config["SWIM_PRO_MOUNT"],
        bitrate=config["MP3_BITRATE"],
        dry_run=args.dry_run,
    )


def cmd_auth(args):
    from sync_n_swim.config import load_config
    from sync_n_swim.spotify import get_playlist_name, get_spotify_client

    config = load_config()
    print("Authenticating with Spotify...")
    sp = get_spotify_client()
    user = sp.current_user()
    print(f"Logged in as: {user['display_name']}")

    name = get_playlist_name(config["SPOTIFY_PLAYLIST_ID"])
    print(f"Playlist: {name}")
    print("Auth token cached. Future runs will use it automatically.")


def cmd_status(args):
    from sync_n_swim.config import load_config
    from sync_n_swim.device import is_device_mounted, scan_device
    from sync_n_swim.spotify import get_playlist_name, get_playlist_tracks

    config = load_config()
    mount = config["SWIM_PRO_MOUNT"]

    print(f"Device: {mount}")
    if is_device_mounted(mount):
        device_tracks = scan_device(mount)
        print(f"  Mounted — {len(device_tracks)} synced track(s)")
    else:
        print("  Not mounted")

    print(f"\nPlaylist: {config['SPOTIFY_PLAYLIST_ID']}")
    try:
        name = get_playlist_name(config["SPOTIFY_PLAYLIST_ID"])
        tracks = get_playlist_tracks(config["SPOTIFY_PLAYLIST_ID"])
        print(f"  Name: {name}")
        print(f"  Tracks: {len(tracks)}")
    except Exception as e:
        print(f"  Error reading playlist: {e}")


def cmd_setup(args):
    ensure_config_dir()

    print("=== sync_n_swim setup ===\n")
    print("You need a Spotify Developer app. Steps:")
    print("  1. Go to https://developer.spotify.com/dashboard")
    print("  2. Create an app (any name)")
    print("  3. Set redirect URI to: http://127.0.0.1:8888/callback")
    print("  4. Copy the Client ID\n")

    client_id = input("Spotify Client ID: ").strip()
    if not client_id:
        print("Client ID is required.")
        sys.exit(1)

    print("\nTo find your playlist ID:")
    print("  Open the playlist in Spotify → Share → Copy link")
    print("  The ID is the part after /playlist/ and before the ?")
    print("  e.g. https://open.spotify.com/playlist/37i9dQZF1DX... → 37i9dQZF1DX...\n")

    playlist_id = input("Spotify Playlist ID: ").strip()
    if not playlist_id:
        print("Playlist ID is required.")
        sys.exit(1)

    env_content = (
        f"SPOTIPY_CLIENT_ID={client_id}\n"
        f"SPOTIFY_PLAYLIST_ID={playlist_id}\n"
        f"SWIM_PRO_MOUNT=/Volumes/SWIM PRO\n"
        f"MP3_BITRATE=192\n"
    )

    ENV_FILE.write_text(env_content)
    print(f"\nConfig saved to {ENV_FILE}")
    print("Run `sync_n_swim auth` to authenticate with Spotify.")


def main():
    parser = argparse.ArgumentParser(
        prog="sync_n_swim",
        description="Sync a Spotify playlist to Shokz OpenSwim Pro",
    )
    sub = parser.add_subparsers(dest="command")

    sync_p = sub.add_parser("sync", help="Sync playlist to device")
    sync_p.add_argument("--dry-run", action="store_true", help="Preview without changes")

    sub.add_parser("auth", help="Authenticate with Spotify")
    sub.add_parser("status", help="Show device and playlist status")
    sub.add_parser("setup", help="Interactive first-time configuration")

    args = parser.parse_args()

    commands = {
        "sync": cmd_sync,
        "auth": cmd_auth,
        "status": cmd_status,
        "setup": cmd_setup,
    }

    if args.command in commands:
        commands[args.command](args)
    else:
        parser.print_help()
