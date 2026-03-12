"""Módulo de integração com API do Spotify."""

from spotify.client import SpotifyClient
from spotify.models import TrackInfo, PlaylistInfo

__all__ = ["SpotifyClient", "TrackInfo", "PlaylistInfo"]
