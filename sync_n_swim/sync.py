import os

from sync_n_swim.device import build_filename, is_device_mounted, scan_device
from sync_n_swim.downloader import download_track
from sync_n_swim.spotify import TrackInfo, get_playlist_tracks


def sync(
    playlist_id: str,
    device_path: str,
    bitrate: str = "192",
    dry_run: bool = False,
) -> None:
    if not is_device_mounted(device_path):
        print(f"Device not mounted at {device_path}")
        return

    print("Fetching Spotify playlist...")
    spotify_tracks = get_playlist_tracks(playlist_id)
    print(f"  Playlist has {len(spotify_tracks)} track(s)")

    print("Scanning device...")
    device_tracks = scan_device(device_path)
    print(f"  Device has {len(device_tracks)} synced track(s)")

    to_delete = set(device_tracks.keys()) - set(spotify_tracks.keys())
    to_download = set(spotify_tracks.keys()) - set(device_tracks.keys())
    already_synced = set(device_tracks.keys()) & set(spotify_tracks.keys())

    print(f"\nSync plan:")
    print(f"  Already synced: {len(already_synced)}")
    print(f"  To download:    {len(to_download)}")
    print(f"  To delete:      {len(to_delete)}")

    if to_delete:
        print("\nDeleting:")
        for track_id in to_delete:
            fname = device_tracks[track_id]
            print(f"  - {fname}")

    if to_download:
        print("\nDownloading:")
        for track_id in to_download:
            t = spotify_tracks[track_id]
            print(f"  + {t.artist} - {t.title}")

    if dry_run:
        print("\n(dry run — no changes made)")
        return

    if not to_delete and not to_download:
        print("\nAlready in sync!")
        return

    # Delete first to free space
    for track_id in to_delete:
        filepath = os.path.join(device_path, device_tracks[track_id])
        os.remove(filepath)
        # Also remove macOS resource fork files
        dot_file = os.path.join(device_path, "._" + device_tracks[track_id])
        if os.path.exists(dot_file):
            os.remove(dot_file)
    if to_delete:
        print(f"\nDeleted {len(to_delete)} track(s)")

    # Download missing tracks
    failed: list[tuple[TrackInfo, str]] = []
    for i, track_id in enumerate(to_download, 1):
        if not is_device_mounted(device_path):
            print("\nDevice disconnected! Stopping sync.")
            break

        track = spotify_tracks[track_id]
        print(f"\n[{i}/{len(to_download)}] {track.artist} - {track.title}")

        try:
            download_track(track, device_path, bitrate)
            print("  Done")
        except Exception as e:
            print(f"  FAILED: {e}")
            failed.append((track, str(e)))

    print(f"\n--- Sync complete ---")
    print(f"Downloaded: {len(to_download) - len(failed)}")
    if failed:
        print(f"Failed:     {len(failed)}")
        for track, err in failed:
            print(f"  ! {track.artist} - {track.title}: {err}")
