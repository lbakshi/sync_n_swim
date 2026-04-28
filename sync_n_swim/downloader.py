import os
import shutil
import subprocess
import sys
import tempfile

from sync_n_swim.device import build_filename
from sync_n_swim.spotify import TrackInfo


def download_track(track: TrackInfo, device_path: str, bitrate: str = "192") -> str:
    """Search YouTube for the track, download as MP3, move to device.

    Returns the destination file path on success.
    Raises on failure.
    """
    search_query = f"{track.artist} - {track.title}"
    filename = build_filename(track.id, track.artist, track.title)
    dest = os.path.join(device_path, filename)

    with tempfile.TemporaryDirectory() as tmpdir:
        output_template = os.path.join(tmpdir, "audio.%(ext)s")
        cmd = [
            os.path.join(os.path.dirname(sys.executable), "yt-dlp"),
            f"ytsearch1:{search_query}",
            "--extract-audio",
            "--audio-format", "mp3",
            "--audio-quality", f"{bitrate}K",
            "--no-playlist",
            "--max-downloads", "1",
            "--output", output_template,
            "--quiet",
            "--no-warnings",
        ]

        result = subprocess.run(cmd, timeout=120)
        # Exit code 101 = --max-downloads limit reached (expected)
        if result.returncode not in (0, 101):
            raise subprocess.CalledProcessError(result.returncode, cmd)

        # yt-dlp may produce audio.mp3 or audio.webm→audio.mp3
        mp3_file = os.path.join(tmpdir, "audio.mp3")
        if not os.path.exists(mp3_file):
            # Look for any mp3 in tmpdir
            for f in os.listdir(tmpdir):
                if f.endswith(".mp3"):
                    mp3_file = os.path.join(tmpdir, f)
                    break
            else:
                raise FileNotFoundError(f"No MP3 produced for: {search_query}")

        shutil.move(mp3_file, dest)

    return dest
