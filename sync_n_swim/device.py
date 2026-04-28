import os
import re

FAT32_ILLEGAL = re.compile(r'[\\/:*?"<>|]')
MAX_FILENAME_LEN = 200


def is_device_mounted(mount_path: str) -> bool:
    return os.path.ismount(mount_path)


def sanitize_for_fat32(text: str) -> str:
    return FAT32_ILLEGAL.sub("_", text)


def build_filename(track_id: str, artist: str, title: str) -> str:
    safe_artist = sanitize_for_fat32(artist)
    safe_title = sanitize_for_fat32(title)
    name = f"{track_id} - {safe_artist} - {safe_title}.mp3"
    if len(name) > MAX_FILENAME_LEN:
        # Keep track_id and artist, truncate title
        prefix = f"{track_id} - {safe_artist} - "
        max_title = MAX_FILENAME_LEN - len(prefix) - 4  # .mp3
        name = f"{prefix}{safe_title[:max_title]}.mp3"
    return name


def parse_track_id(filename: str) -> str | None:
    match = re.match(r"^([A-Za-z0-9]{22}) - ", filename)
    return match.group(1) if match else None


def scan_device(device_path: str) -> dict[str, str]:
    """Returns {spotify_track_id: filename} for recognized mp3 files."""
    tracks: dict[str, str] = {}
    unrecognized: list[str] = []

    for f in os.listdir(device_path):
        if not f.lower().endswith(".mp3"):
            continue
        track_id = parse_track_id(f)
        if track_id:
            tracks[track_id] = f
        else:
            unrecognized.append(f)

    if unrecognized:
        print(f"  {len(unrecognized)} unrecognized file(s) on device (legacy/manual)")

    return tracks
