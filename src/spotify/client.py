"""Cliente para integração com Spotify Web API."""

import re
from pathlib import Path
from typing import Optional
import spotipy
from spotipy.oauth2 import SpotifyOAuth
from tenacity import retry, stop_after_attempt, wait_exponential
import structlog

from spotify.models import TrackInfo, PlaylistInfo
from utils.exceptions import SpotifyAPIError, ValidationError

logger = structlog.get_logger()

# Scopes necessários para ler playlists (públicas, privadas e colaborativas).
# user-read-private permite à API inferir o mercado do usuário e retornar as faixas.
SPOTIFY_PLAYLIST_SCOPES = (
    "playlist-read-private playlist-read-collaborative user-read-private"
)


class SpotifyClient:
    """Cliente para interação com Spotify Web API.
    
    Usa OAuth (Authorization Code) para acessar playlists; exige login
    prévio via `djdownloader spotify login`.
    
    Attributes:
        client_id: Spotify Client ID
        client_secret: Spotify Client Secret
        redirect_uri: URI de redirect configurada no Dashboard
        cache_path: Caminho do arquivo de cache do token
    """

    def __init__(
        self,
        client_id: str,
        client_secret: str,
        redirect_uri: str,
        cache_path: Optional[Path] = None,
    ):
        """Inicializa cliente Spotify com OAuth.
        
        Args:
            client_id: Spotify Client ID
            client_secret: Spotify Client Secret
            redirect_uri: Redirect URI (ex: http://127.0.0.1:9090)
            cache_path: Caminho para cache do token OAuth (opcional)
            
        Raises:
            SpotifyAPIError: Se credenciais faltando ou token não obtido
        """
        if not client_id or not client_secret:
            raise SpotifyAPIError(
                "Credenciais do Spotify não configuradas. "
                "Configure SPOTIFY_CLIENT_ID e SPOTIFY_CLIENT_SECRET no .env"
            )
        if not redirect_uri:
            raise SpotifyAPIError(
                "SPOTIFY_REDIRECT_URI não configurado. "
                "Adicione no .env (ex: http://127.0.0.1:9090) e no Dashboard do Spotify."
            )

        cache_path = cache_path or Path(".cache/spotify_oauth_token")
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cache_str = str(cache_path)

        try:
            auth_manager = SpotifyOAuth(
                client_id=client_id,
                client_secret=client_secret,
                redirect_uri=redirect_uri,
                scope=SPOTIFY_PLAYLIST_SCOPES,
                cache_path=cache_str,
            )
            token_info = auth_manager.get_cached_token()
            if not token_info:
                raise SpotifyAPIError(
                    "Nenhum token OAuth encontrado. A API do Spotify exige login de usuário "
                    "para acessar playlists.\n\n"
                    "Execute uma vez: djdownloader spotify login\n"
                    "Depois use normalmente: djdownloader process <url_da_playlist>"
                )
            self.sp = spotipy.Spotify(auth_manager=auth_manager)
            # Prova rápida de que o token funciona e obtém país para market em playlist_tracks
            user = self.sp.current_user()
            self._user_country: Optional[str] = (user or {}).get("country") or None
            logger.info(
                "spotify_client_initialized",
                client_id=client_id[:8] + "...",
                user_country=self._user_country,
            )
        except SpotifyAPIError:
            raise
        except Exception as e:
            raise SpotifyAPIError(f"Falha ao autenticar com Spotify: {e}")

    @staticmethod
    def extract_playlist_id(url_or_uri: str) -> str:
        """Extrai ID de playlist de URL ou URI do Spotify.
        
        Args:
            url_or_uri: URL ou URI da playlist
            
        Returns:
            ID da playlist
            
        Raises:
            ValidationError: Se formato é inválido
            
        Examples:
            >>> SpotifyClient.extract_playlist_id("https://open.spotify.com/playlist/37i9dQZF1DX...")
            '37i9dQZF1DX...'
            >>> SpotifyClient.extract_playlist_id("spotify:playlist:37i9dQZF1DX...")
            '37i9dQZF1DX...'
        """
        # Regex para URL: https://open.spotify.com/playlist/{id}
        url_match = re.search(r"open\.spotify\.com/playlist/([a-zA-Z0-9]+)", url_or_uri)
        if url_match:
            return url_match.group(1)

        # Regex para URI: spotify:playlist:{id}
        uri_match = re.search(r"spotify:playlist:([a-zA-Z0-9]+)", url_or_uri)
        if uri_match:
            return uri_match.group(1)

        # Se não matchou nenhum padrão, pode ser já o ID
        if re.match(r"^[a-zA-Z0-9]{22}$", url_or_uri):
            return url_or_uri

        raise ValidationError(
            f"Formato de playlist inválido: {url_or_uri}. "
            "Use URL (https://open.spotify.com/playlist/...) ou URI (spotify:playlist:...)"
        )

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True,
    )
    def get_playlist_info(self, playlist_url: str) -> PlaylistInfo:
        """Obtém informações completas de uma playlist.
        
        Args:
            playlist_url: URL ou URI da playlist
            
        Returns:
            PlaylistInfo com todos os metadados
            
        Raises:
            SpotifyAPIError: Se falha ao buscar playlist
            ValidationError: Se URL é inválida
        """
        try:
            playlist_id = self.extract_playlist_id(playlist_url)
            logger.info("fetching_playlist", playlist_id=playlist_id)

            # Busca metadados da playlist
            playlist_data = self.sp.playlist(playlist_id)

            # Busca todas as tracks (com paginação)
            tracks = self._fetch_all_playlist_tracks(playlist_id)

            # Busca gêneros dos artistas (batch)
            self._enrich_with_genres(tracks)

            # total_tracks: API pode não retornar tracks no playlist() (ex.: fields limitados)
            total = playlist_data.get("tracks", {}).get("total")
            if total is None:
                total = len(tracks)

            owner_data = playlist_data.get("owner") or {}
            playlist_info = PlaylistInfo(
                name=playlist_data.get("name", ""),
                description=playlist_data.get("description", ""),
                owner=owner_data.get("display_name", ""),
                spotify_id=playlist_id,
                spotify_uri=playlist_data.get("uri", ""),
                total_tracks=total,
                tracks=tracks,
                collaborative=playlist_data.get("collaborative", False),
                public=playlist_data.get("public", False),
                snapshot_id=playlist_data.get("snapshot_id", ""),
            )

            logger.info(
                "playlist_fetched",
                playlist_name=playlist_info.name,
                total_tracks=len(tracks),
                duration=playlist_info.total_duration_formatted,
            )

            return playlist_info

        except ValidationError:
            raise
        except Exception as e:
            logger.error("playlist_fetch_failed", error=str(e), playlist_url=playlist_url)
            raise SpotifyAPIError(f"Falha ao buscar playlist: {e}")

    def _fetch_all_playlist_tracks(self, playlist_id: str) -> list[TrackInfo]:
        """Busca todas as tracks de uma playlist com paginação.
        
        Args:
            playlist_id: ID da playlist
            
        Returns:
            Lista de TrackInfo
        """
        tracks: list[TrackInfo] = []
        offset = 0
        limit = 100

        while True:
            # market=US: no BR a API pode devolver track=null para todas (relinking). Para obter
            # metadados (artista/título) usamos US; o download é feito via yt-dlp por busca.
            results = self.sp.playlist_tracks(
                playlist_id, offset=offset, limit=limit, market="US"
            )

            items = results.get("items", [])
            # Novo endpoint /playlists/{id}/items retorna "item"; o antigo retornava "track"
            null_count = sum(
                1 for it in items
                if (it.get("track") or it.get("item")) is None
            )
            if offset == 0 and null_count > 0:
                logger.warning(
                    "playlist_tracks_null",
                    playlist_id=playlist_id,
                    null_tracks=null_count,
                    total=len(items),
                )

            for pl_item in items:
                track_data = pl_item.get("track") or pl_item.get("item")
                if track_data is None:
                    continue
                if track_data.get("type") == "episode":
                    # Ignorar episódios de podcast; processar só músicas
                    continue

                # Extrai informações
                track_info = TrackInfo(
                    title=track_data["name"],
                    artist=track_data["artists"][0]["name"],
                    artists=[artist["name"] for artist in track_data["artists"]],
                    album=track_data["album"]["name"],
                    duration_ms=track_data["duration_ms"],
                    spotify_id=track_data["id"],
                    spotify_uri=track_data["uri"],
                    isrc=track_data.get("external_ids", {}).get("isrc"),
                    release_date=track_data["album"].get("release_date", ""),
                    album_art_url=self._get_best_image_url(track_data["album"]["images"]),
                    popularity=track_data.get("popularity", 0),
                    preview_url=track_data.get("preview_url"),
                )

                tracks.append(track_info)

            # Verificar se há mais páginas
            if results["next"] is None:
                break

            offset += limit

        return tracks

    def _enrich_with_genres(self, tracks: list[TrackInfo]) -> None:
        """Enriquece tracks com informações de gênero dos artistas.
        
        Modifica as tracks in-place adicionando gêneros.
        
        Args:
            tracks: Lista de TrackInfo para enriquecer
        """
        # Coleta IDs únicos de artistas
        artist_ids = set()
        for track in tracks:
            # Pega ID do primeiro artista (principal)
            # Na API real, precisaríamos buscar IDs, mas track já tem artist name
            pass

        # Por limitação do spotipy, precisamos buscar artistas por ID
        # Para simplificar MVP, vamos buscar gêneros por álbum e artista posteriormente
        # ou usar API de search. Por ora, vamos deixar como Unknown para implementação futura.

        # TODO: Implementar busca de gêneros via artist IDs em lote
        # Para MVP, vamos inferir gêneros básicos via heurísticas ou deixar Unknown
        for track in tracks:
            # Placeholder: podemos adicionar lógica de inferência ou busca posterior
            track.genres = ["Electronic"]  # Placeholder para MVP

    @staticmethod
    def _get_best_image_url(images: list[dict]) -> str:
        """Seleciona URL da imagem de maior resolução.
        
        Args:
            images: Lista de imagens do Spotify
            
        Returns:
            URL da melhor imagem ou string vazia
        """
        if not images:
            return ""

        # Imagens vêm ordenadas por tamanho (maior primeiro)
        return images[0]["url"]

    def search_track(self, query: str) -> Optional[TrackInfo]:
        """Busca uma track específica por query.
        
        Args:
            query: String de busca (ex: "Artist - Track Name")
            
        Returns:
            TrackInfo da melhor match ou None se não encontrado
        """
        try:
            results = self.sp.search(q=query, type="track", limit=1)
            tracks = results.get("tracks", {}).get("items", [])

            if not tracks:
                logger.warning("track_not_found", query=query)
                return None

            track_data = tracks[0]
            return TrackInfo(
                title=track_data["name"],
                artist=track_data["artists"][0]["name"],
                artists=[artist["name"] for artist in track_data["artists"]],
                album=track_data["album"]["name"],
                duration_ms=track_data["duration_ms"],
                spotify_id=track_data["id"],
                spotify_uri=track_data["uri"],
                isrc=track_data.get("external_ids", {}).get("isrc"),
                release_date=track_data["album"].get("release_date", ""),
                album_art_url=self._get_best_image_url(track_data["album"]["images"]),
                popularity=track_data.get("popularity", 0),
                preview_url=track_data.get("preview_url"),
            )

        except Exception as e:
            logger.error("track_search_failed", error=str(e), query=query)
            return None
