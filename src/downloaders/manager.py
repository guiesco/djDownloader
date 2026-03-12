"""Download manager com sistema de fallback."""

from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Iterator
import structlog

from downloaders.base import BaseDownloader, DownloadResult, DownloadStatus
from downloaders.spotdl_downloader import SpotDLDownloader
from downloaders.ytdlp_downloader import YTDLPDownloader
from spotify.models import TrackInfo

logger = structlog.get_logger()


class DownloadManager:
    """Gerenciador de downloads com sistema de fallback multi-source.
    
    Tenta downloaders na ordem: spotdl → yt-dlp
    Se um falha, tenta o próximo automaticamente.
    """

    def __init__(
        self,
        output_dir: Path,
        max_workers: int = 5,
        min_bitrate: int = 256,
    ):
        """Inicializa download manager.
        
        Args:
            output_dir: Diretório para downloads
            max_workers: Número máximo de downloads paralelos
            min_bitrate: Bitrate mínimo aceitável em kbps
        """
        self.output_dir = output_dir
        self.max_workers = max_workers
        self.min_bitrate = min_bitrate

        # Inicializa downloaders na ordem de preferência
        self.downloaders: list[BaseDownloader] = [
            SpotDLDownloader(output_dir, min_bitrate),
            YTDLPDownloader(output_dir, min_bitrate),
        ]

        # Filtra apenas downloaders disponíveis
        self.available_downloaders = [d for d in self.downloaders if d.is_available()]

        if not self.available_downloaders:
            logger.warning("no_downloaders_available")
        else:
            logger.info(
                "download_manager_initialized",
                available_downloaders=[d.get_name() for d in self.available_downloaders],
                max_workers=max_workers,
            )

    def download_with_fallback(self, track_info: TrackInfo) -> DownloadResult:
        """Baixa track tentando cada downloader em sequência.
        
        Args:
            track_info: Informações da track
            
        Returns:
            DownloadResult (sucesso ou falha de todos os downloaders)
        """
        if not self.available_downloaders:
            return DownloadResult(
                track_info=track_info,
                status=DownloadStatus.FAILED,
                error_message="Nenhum downloader disponível",
                source="none",
            )

        last_result = None

        for downloader in self.available_downloaders:
            logger.info(
                "trying_downloader",
                track=track_info.title,
                downloader=downloader.get_name(),
            )

            result = downloader.download(track_info)

            if result.success:
                return result

            # Guarda último resultado para retornar se todos falharem
            last_result = result

            logger.warning(
                "downloader_failed",
                track=track_info.title,
                downloader=downloader.get_name(),
                error=result.error_message,
            )

        # Todos os downloaders falharam
        logger.error("all_downloaders_failed", track=track_info.title)
        return last_result or DownloadResult(
            track_info=track_info,
            status=DownloadStatus.FAILED,
            error_message="Todos os downloaders falharam",
            source="all",
        )

    def download_all(
        self, tracks: list[TrackInfo], progress_callback=None
    ) -> Iterator[DownloadResult]:
        """Baixa múltiplas tracks em paralelo.
        
        Args:
            tracks: Lista de tracks para baixar
            progress_callback: Função opcional para reportar progresso
            
        Yields:
            DownloadResult para cada track processada
        """
        logger.info("download_batch_start", total_tracks=len(tracks))

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submete todos os downloads
            future_to_track = {
                executor.submit(self.download_with_fallback, track): track for track in tracks
            }

            # Processa conforme completam
            for future in as_completed(future_to_track):
                track = future_to_track[future]

                try:
                    result = future.result()

                    if progress_callback:
                        progress_callback(result)

                    yield result

                except Exception as e:
                    logger.error("download_exception", track=track.title, error=str(e))
                    yield DownloadResult(
                        track_info=track,
                        status=DownloadStatus.FAILED,
                        error_message=f"Exceção durante download: {e}",
                        source="manager",
                    )

    def download_single(self, track_info: TrackInfo) -> DownloadResult:
        """Baixa uma única track (wrapper para download_with_fallback).
        
        Args:
            track_info: Informações da track
            
        Returns:
            DownloadResult
        """
        return self.download_with_fallback(track_info)
