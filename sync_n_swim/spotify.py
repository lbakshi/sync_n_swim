from dataclasses import dataclass

import spotipy
from spotipy.oauth2 import SpotifyPKCE

from sync_n_swim.config import CACHE_FILE, ensure_config_dir


@dataclass
class TrackInfo:
    id: str
    title: str
    artist: str


def get_spotify_client() -> spotipy.Spotify:
    ensure_config_dir()
    auth_manager = SpotifyPKCE(
        scope="playlist-read-private playlist-read-collaborative",
        cache_path=str(CACHE_FILE),
        open_browser=True,
    )
    return spotipy.Spotify(auth_manager=auth_manager)


def get_playlist_tracks(playlist_id: str) -> dict[str, TrackInfo]:
    sp = get_spotify_client()
    tracks: dict[str, TrackInfo] = {}
    results = sp.playlist_items(playlist_id, additional_types=["track"])

    while results:
        for entry in results["items"]:
            track = entry.get("track") or entry.get("item")
            if not track or not track.get("id"):
                continue
            artist = ", ".join(a["name"] for a in track["artists"])
            tracks[track["id"]] = TrackInfo(
                id=track["id"],
                title=track["name"],
                artist=artist,
            )
        results = sp.next(results) if results.get("next") else None

    return tracks


def get_playlist_name(playlist_id: str) -> str:
    sp = get_spotify_client()
    return sp.playlist(playlist_id, fields="name")["name"]
