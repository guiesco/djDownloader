"""Downloader usando spotdl (compatível com API 3.x e 4.x)."""

import os
import time
from pathlib import Path
import structlog

from downloaders.base import BaseDownloader, DownloadResult, DownloadStatus
from spotify.models import TrackInfo

logger = structlog.get_logger()


def _is_spotdl_v4() -> bool:
    """Detecta se a API instalada é spotdl 4.x (Spotdl aceita output/audio_format no __init__)."""
    try:
        from spotdl import Spotdl
        import inspect
        params = inspect.signature(Spotdl.__init__).parameters
        return "output" in params
    except Exception:
        return False


class SpotDLDownloader(BaseDownloader):
    """Downloader usando spotdl (wrapper especializado para Spotify)."""

    def is_available(self) -> bool:
        """Verifica se spotdl está disponível."""
        try:
            import spotdl  # noqa: F401

            return True
        except ImportError:
            return False

    def download(self, track_info: TrackInfo) -> DownloadResult:
        """Baixa track usando spotdl (API 3.x ou 4.x conforme instalação).

        Args:
            track_info: Informações da track

        Returns:
            DownloadResult com status do download
        """
        if not self.is_available():
            return DownloadResult(
                track_info=track_info,
                status=DownloadStatus.FAILED,
                error_message="spotdl não está instalado",
                source="spotdl",
            )

        start_time = time.time()

        try:
            if _is_spotdl_v4():
                return self._download_v4(track_info, start_time)
            return self._download_v3(track_info, start_time)
        except Exception as e:
            duration = time.time() - start_time
            logger.error("spotdl_download_failed", track=track_info.title, error=str(e))
            return DownloadResult(
                track_info=track_info,
                status=DownloadStatus.FAILED,
                error_message=str(e),
                source="spotdl",
                duration_seconds=duration,
            )

    def _download_v4(self, track_info: TrackInfo, start_time: float) -> DownloadResult:
        """API 4.x: Song.from_url, Spotdl(output=..., audio_format=...), download(song) -> (path, _)."""
        from spotdl import Spotdl
        from spotdl.types.song import Song

        logger.info("spotdl_download_start", track=track_info.title, artist=track_info.artist)

        spotdl_client = Spotdl(
            client_id=None,
            client_secret=None,
            output=str(self.output_dir),
            audio_format="mp3",
            bitrate="320k",
        )
        song = Song.from_url(track_info.spotify_uri)
        downloaded_path, _ = spotdl_client.download(song)

        if not downloaded_path:
            raise Exception("spotdl não retornou caminho do arquivo")

        return self._build_success_result(track_info, Path(downloaded_path), start_time)

    def _download_v3(self, track_info: TrackInfo, start_time: float) -> DownloadResult:
        """API 3.x: Spotdl(client_id, client_secret, downloader_settings), search([url]), download(song) -> (song, path)."""
        client_id = os.getenv("SPOTIFY_CLIENT_ID", "")
        client_secret = os.getenv("SPOTIFY_CLIENT_SECRET", "")
        if not client_id or not client_secret:
            return DownloadResult(
                track_info=track_info,
                status=DownloadStatus.FAILED,
                error_message="SPOTIFY_CLIENT_ID e SPOTIFY_CLIENT_SECRET são obrigatórios para spotdl 3.x",
                source="spotdl",
                duration_seconds=time.time() - start_time,
            )

        from spotdl import Spotdl

        logger.info("spotdl_download_start", track=track_info.title, artist=track_info.artist)

        downloader_settings = {
            "output": str(self.output_dir),
            "format": "mp3",
        }
        spotdl_client = Spotdl(
            client_id=client_id,
            client_secret=client_secret,
            downloader_settings=downloader_settings,
        )
        songs = spotdl_client.search([track_info.spotify_uri])
        if not songs:
            raise Exception("spotdl não encontrou a track")

        _, downloaded_path = spotdl_client.download(songs[0])
        if not downloaded_path:
            raise Exception("spotdl não retornou caminho do arquivo")

        return self._build_success_result(track_info, Path(downloaded_path), start_time)

    def _build_success_result(
        self, track_info: TrackInfo, file_path: Path, start_time: float
    ) -> DownloadResult:
        """Monta DownloadResult de sucesso e valida qualidade."""
        is_valid, bitrate = self.validate_quality(file_path)
        if not is_valid:
            logger.warning(
                "spotdl_low_quality",
                track=track_info.title,
                bitrate=bitrate,
                min_bitrate=self.min_bitrate,
            )
        duration = time.time() - start_time
        logger.info(
            "spotdl_download_success",
            track=track_info.title,
            bitrate=bitrate,
            duration=duration,
        )
        return DownloadResult(
            track_info=track_info,
            status=DownloadStatus.SUCCESS,
            file_path=file_path,
            bitrate=bitrate,
            format="mp3",
            source="spotdl",
            duration_seconds=duration,
        )
