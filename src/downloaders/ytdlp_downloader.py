"""Downloader usando yt-dlp."""

import time
import unicodedata
from pathlib import Path
import structlog

from downloaders.base import BaseDownloader, DownloadResult, DownloadStatus
from spotify.models import TrackInfo
from utils.exceptions import DownloadError
from utils.file_manager import sanitize_filename

logger = structlog.get_logger()


class YTDLPDownloader(BaseDownloader):
    """Downloader usando yt-dlp para buscar áudio no YouTube e outras plataformas."""

    def is_available(self) -> bool:
        """Verifica se yt-dlp está disponível."""
        try:
            import yt_dlp

            return True
        except ImportError:
            return False

    def download(self, track_info: TrackInfo) -> DownloadResult:
        """Baixa track usando yt-dlp.
        
        Args:
            track_info: Informações da track
            
        Returns:
            DownloadResult com status do download
        """
        if not self.is_available():
            return DownloadResult(
                track_info=track_info,
                status=DownloadStatus.FAILED,
                error_message="yt-dlp não está instalado",
                source="ytdlp",
            )

        start_time = time.time()

        try:
            import yt_dlp

            # Query de busca otimizada
            search_query = f"ytsearch1:{track_info.search_query()}"

            # Nome ASCII-only, espaços → underscore, para evitar falhas de move no yt-dlp (path com espaços)
            safe_name = sanitize_filename(f"{track_info.artist} - {track_info.title}")
            ascii_name = "".join(c if ord(c) < 128 else "_" for c in safe_name).strip("_") or "track"
            safe_stem = ascii_name.replace(" ", "_")
            output_template = str(self.output_dir / f"{safe_stem}.%(ext)s")

            # Opções do yt-dlp
            ydl_opts = {
                "format": "bestaudio/best",
                "outtmpl": output_template,
                "quiet": True,
                "no_warnings": True,
                "extract_audio": True,
                "postprocessors": [
                    {
                        "key": "FFmpegExtractAudio",
                        "preferredcodec": "mp3",
                        "preferredquality": "320",
                    }
                ],
            }

            logger.info("ytdlp_download_start", track=track_info.title, artist=track_info.artist)

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(search_query, download=True)

                if not info or "entries" not in info or not info["entries"]:
                    raise DownloadError("Nenhum resultado encontrado no YouTube")

                # Pega informações da primeira entrada (melhor match)
                video_info = info["entries"][0]

            # Encontra arquivo baixado
            downloaded_file = self._find_downloaded_file(track_info)

            if not downloaded_file or not downloaded_file.exists():
                raise DownloadError("Arquivo baixado não encontrado")

            # Valida qualidade
            is_valid, bitrate = self.validate_quality(downloaded_file)

            if not is_valid:
                logger.warning(
                    "ytdlp_low_quality",
                    track=track_info.title,
                    bitrate=bitrate,
                    min_bitrate=self.min_bitrate,
                )

            duration = time.time() - start_time

            logger.info(
                "ytdlp_download_success",
                track=track_info.title,
                bitrate=bitrate,
                duration=duration,
            )

            return DownloadResult(
                track_info=track_info,
                status=DownloadStatus.SUCCESS,
                file_path=downloaded_file,
                bitrate=bitrate,
                format="mp3",
                source="ytdlp",
                duration_seconds=duration,
            )

        except Exception as e:
            duration = time.time() - start_time
            logger.error("ytdlp_download_failed", track=track_info.title, error=str(e))

            return DownloadResult(
                track_info=track_info,
                status=DownloadStatus.FAILED,
                error_message=str(e),
                source="ytdlp",
                duration_seconds=duration,
            )

    def _find_downloaded_file(self, track_info: TrackInfo) -> Path | None:
        """Encontra arquivo baixado no output_dir (nome no disco: ASCII, underscores)."""
        safe_name = sanitize_filename(f"{track_info.artist} - {track_info.title}")
        ascii_name = "".join(c if ord(c) < 128 else "_" for c in safe_name).strip("_") or "track"
        safe_stem = ascii_name.replace(" ", "_")

        for ext in [".mp3", ".m4a", ".opus", ".webm"]:
            candidate = self.output_dir / f"{safe_stem}{ext}"
            if candidate.exists():
                return candidate

        # Fallback: match por stem NFC
        safe_nfc = unicodedata.normalize("NFC", safe_name)
        for f in self.output_dir.glob("*.*"):
            if unicodedata.normalize("NFC", f.stem) == safe_nfc:
                return f
        return None
