"""Modelos de dados para integração Spotify."""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class TrackInfo:
    """Informações de uma track do Spotify.
    
    Attributes:
        title: Nome da música
        artist: Nome do artista principal
        artists: Lista de todos os artistas
        album: Nome do álbum
        duration_ms: Duração em milissegundos
        spotify_id: ID único do Spotify
        spotify_uri: URI completo (spotify:track:xxx)
        isrc: International Standard Recording Code
        genres: Lista de gêneros musicais
        release_date: Data de lançamento (YYYY-MM-DD)
        album_art_url: URL da capa do álbum (maior resolução disponível)
        popularity: Popularidade no Spotify (0-100)
        preview_url: URL do preview de 30s (pode ser None)
    """

    title: str
    artist: str
    artists: list[str]
    album: str
    duration_ms: int
    spotify_id: str
    spotify_uri: str
    isrc: Optional[str] = None
    genres: list[str] = field(default_factory=list)
    release_date: str = ""
    album_art_url: str = ""
    popularity: int = 0
    preview_url: Optional[str] = None

    def search_query(self) -> str:
        """Gera query otimizada para busca em downloaders.
        
        Returns:
            String no formato "Artista - Título"
        """
        return f"{self.artist} - {self.title}"

    @property
    def duration_seconds(self) -> int:
        """Duração em segundos (arredondado)."""
        return round(self.duration_ms / 1000)

    @property
    def primary_genre(self) -> str:
        """Retorna o gênero principal ou 'Unknown'."""
        return self.genres[0] if self.genres else "Unknown"


@dataclass
class PlaylistInfo:
    """Informações de uma playlist do Spotify.
    
    Attributes:
        name: Nome da playlist
        description: Descrição da playlist
        owner: Nome do dono da playlist
        spotify_id: ID único da playlist
        spotify_uri: URI completo (spotify:playlist:xxx)
        total_tracks: Número total de tracks
        tracks: Lista de TrackInfo
        collaborative: Se é playlist colaborativa
        public: Se é playlist pública
        snapshot_id: ID do snapshot atual da playlist
    """

    name: str
    description: str
    owner: str
    spotify_id: str
    spotify_uri: str
    total_tracks: int
    tracks: list[TrackInfo] = field(default_factory=list)
    collaborative: bool = False
    public: bool = True
    snapshot_id: str = ""

    @property
    def total_duration_ms(self) -> int:
        """Duração total da playlist em milissegundos."""
        return sum(track.duration_ms for track in self.tracks)

    @property
    def total_duration_formatted(self) -> str:
        """Duração total formatada como HH:MM:SS."""
        total_seconds = self.total_duration_ms // 1000
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60

        if hours > 0:
            return f"{hours}:{minutes:02d}:{seconds:02d}"
        return f"{minutes}:{seconds:02d}"

    @property
    def genre_distribution(self) -> dict[str, int]:
        """Retorna distribuição de gêneros na playlist.
        
        Returns:
            Dicionário {gênero: contagem}
        """
        distribution: dict[str, int] = {}
        for track in self.tracks:
            genre = track.primary_genre
            distribution[genre] = distribution.get(genre, 0) + 1
        return distribution
