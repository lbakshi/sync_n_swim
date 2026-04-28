import os
from pathlib import Path

from dotenv import load_dotenv

CONFIG_DIR = Path.home() / ".config" / "sync_n_swim"
ENV_FILE = CONFIG_DIR / ".env"
CACHE_FILE = CONFIG_DIR / ".cache"

DEFAULTS = {
    "SWIM_PRO_MOUNT": "/Volumes/SWIM PRO",
    "MP3_BITRATE": "192",
    "SPOTIPY_REDIRECT_URI": "http://127.0.0.1:8888/callback",
}


def load_config() -> dict[str, str]:
    load_dotenv(ENV_FILE)

    config = {}
    for key, default in DEFAULTS.items():
        config[key] = os.environ.get(key, default)

    for key in ("SPOTIPY_CLIENT_ID", "SPOTIFY_PLAYLIST_ID"):
        val = os.environ.get(key)
        if not val:
            raise SystemExit(
                f"Missing {key}. Run `sync_n_swim setup` or set it in {ENV_FILE}"
            )
        config[key] = val

    # spotipy reads these from env
    os.environ["SPOTIPY_CLIENT_ID"] = config["SPOTIPY_CLIENT_ID"]
    os.environ["SPOTIPY_REDIRECT_URI"] = config["SPOTIPY_REDIRECT_URI"]

    return config


def ensure_config_dir():
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
