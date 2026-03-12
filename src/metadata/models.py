"""Modelos de dados para metadados."""

from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass
class TagData:
    """Dados de tags para escrever em arquivo de áudio.
    
    Attributes:
        title: Título da música
        artist: Artista principal
        album: Nome do álbum
        album_artist: Artista do álbum (opcional)
        year: Ano de lançamento
        genre: Gênero musical
        bpm: Batidas por minuto (inteiro)
        key: Key musical (ex: "C Major")
        camelot: Código Camelot (ex: "8B")
        comment: Comentários adicionais
        artwork_url: URL da capa (para download)
        artwork_data: Dados binários da capa (bytes)
        isrc: International Standard Recording Code
        track_number: Número da track no álbum
        disc_number: Número do disco
    """

    title: str
    artist: str
    album: str
    album_artist: Optional[str] = None
    year: str = ""
    genre: str = ""
    bpm: int = 0
    key: str = ""
    camelot: str = ""
    comment: str = ""
    artwork_url: str = ""
    artwork_data: Optional[bytes] = None
    isrc: Optional[str] = None
    track_number: Optional[int] = None
    disc_number: Optional[int] = None

    def to_dict(self) -> dict:
        """Converte para dicionário."""
        return {
            "title": self.title,
            "artist": self.artist,
            "album": self.album,
            "album_artist": self.album_artist or self.artist,
            "year": self.year,
            "genre": self.genre,
            "bpm": self.bpm,
            "key": self.key,
            "camelot": self.camelot,
            "comment": self.comment,
            "isrc": self.isrc,
            "track_number": self.track_number,
            "disc_number": self.disc_number,
        }
