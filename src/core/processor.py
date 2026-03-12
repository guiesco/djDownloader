"""Processador principal - orquestra todo o pipeline."""

import time
from pathlib import Path
import zipfile
import structlog

from core.models import ProcessingResult, ProcessedTrack, FailedTrack
from spotify.client import SpotifyClient
from spotify.models import TrackInfo
from downloaders.manager import DownloadManager
from downloaders.base import DownloadStatus
from audio.analyzer import AudioAnalyzer
from metadata.tagger import MetadataTagger
from metadata.models import TagData
from utils.file_manager import FileOrganizer
from utils.config import ConfigRepository

logger = structlog.get_logger()


class PlaylistProcessor:
    """Processador principal de playlists.
    
    Orquestra todo o pipeline: Spotify → Download → Analyze → Tag → Organize → Package
    """

    def __init__(self, config: ConfigRepository):
        """Inicializa processor.
        
        Args:
            config: Repositório de configuração
        """
        self.config = config

        # Valida credenciais
        config.validate_spotify_credentials()

        # Inicializa componentes (OAuth para acesso a playlists)
        self.spotify_client = SpotifyClient(
            client_id=config.spotify_client_id,
            client_secret=config.spotify_client_secret,
            redirect_uri=config.spotify_redirect_uri,
            cache_path=config.spotify_token_cache_path,
        )

        self.download_manager = DownloadManager(
            output_dir=config.default_output_dir / "temp_downloads",
            max_workers=config.max_parallel_downloads,
            min_bitrate=config.min_bitrate,
        )

        self.audio_analyzer = AudioAnalyzer(
            use_essentia=config.use_essentia,
            mode=config.analysis_mode,
        )

        self.metadata_tagger = MetadataTagger()

        self.file_organizer = FileOrganizer(
            output_dir=config.default_output_dir,
            organize_by=config.organize_by,
        )

        logger.info("playlist_processor_initialized")

    def process(
        self,
        playlist_url: str,
        progress_callback=None,
        skip_analysis: bool = False,
    ) -> ProcessingResult:
        """Processa playlist completa.
        
        Args:
            playlist_url: URL da playlist do Spotify
            progress_callback: Callback opcional para progresso
            skip_analysis: Se True, pula análise de áudio
            
        Returns:
            ProcessingResult com estatísticas
        """
        start_time = time.time()
        result = ProcessingResult()

        try:
            # 1. Extrai informações da playlist do Spotify
            logger.info("stage_1_spotify", url=playlist_url)
            playlist_info = self.spotify_client.get_playlist_info(playlist_url)

            logger.info(
                "playlist_extracted",
                name=playlist_info.name,
                total_tracks=playlist_info.total_tracks,
            )

            if not playlist_info.tracks:
                logger.warning("playlist_empty")
                return result

            # 2. Download de áudio
            logger.info("stage_2_download", total=len(playlist_info.tracks))
            downloaded_tracks = []

            for download_result in self.download_manager.download_all(playlist_info.tracks):
                if download_result.success:
                    downloaded_tracks.append(download_result)
                else:
                    # Track falhou no download
                    result.failed_tracks.append(
                        FailedTrack(
                            track_info=download_result.track_info,
                            error_message=download_result.error_message,
                            stage="download",
                        )
                    )

                if progress_callback:
                    progress_callback("download", len(downloaded_tracks), len(playlist_info.tracks))

            logger.info("download_phase_complete", successful=len(downloaded_tracks))

            # 3. Processar cada track baixada
            for i, download_result in enumerate(downloaded_tracks, 1):
                try:
                    self._process_single_track(
                        download_result=download_result,
                        result=result,
                        skip_analysis=skip_analysis,
                    )

                    if progress_callback:
                        progress_callback("process", i, len(downloaded_tracks))

                except Exception as e:
                    logger.error(
                        "track_processing_failed",
                        track=download_result.track_info.title,
                        error=str(e),
                    )
                    result.failed_tracks.append(
                        FailedTrack(
                            track_info=download_result.track_info,
                            error_message=str(e),
                            stage="processing",
                        )
                    )

            # 4. Criar arquivo de resumo
            if result.successful_tracks:
                tracks_info = [
                    {
                        "title": t.track_info.title,
                        "artist": t.track_info.artist,
                        "bpm": t.analysis.bpm_rounded,
                        "camelot": t.analysis.camelot,
                        "genre": t.track_info.primary_genre,
                        "filename": t.file_path.name,
                    }
                    for t in result.successful_tracks
                ]

                self.file_organizer.create_summary_file(
                    self.config.default_output_dir,
                    tracks_info,
                )

            # 5. Criar ZIP se configurado
            if self.config.create_zip and result.successful_tracks:
                logger.info("stage_5_packaging")
                result.zip_path = self._create_zip_package(
                    playlist_info.name,
                    result,
                )

            # 6. Cleanup
            if self.config.cleanup_temp_files:
                self._cleanup_temp_files()

            result.total_duration_seconds = time.time() - start_time
            result.output_path = self.config.default_output_dir

            logger.info(
                "processing_complete",
                successful=len(result.successful_tracks),
                failed=len(result.failed_tracks),
                duration=result.total_duration_seconds,
            )

            return result

        except Exception as e:
            logger.error("processing_failed", error=str(e))
            raise

    def _process_single_track(
        self,
        download_result,
        result: ProcessingResult,
        skip_analysis: bool,
    ) -> None:
        """Processa uma única track (analyze → tag → organize).
        
        Args:
            download_result: Resultado do download
            result: ProcessingResult para atualizar
            skip_analysis: Se True, pula análise
        """
        track_info = download_result.track_info
        file_path = download_result.file_path

        # Análise de áudio (BPM/Key)
        if skip_analysis:
            # Usa valores padrão
            from audio.analyzer import AudioAnalysis

            analysis = AudioAnalysis(bpm=128.0, key="C Major", camelot="8B")
        else:
            analysis = self.audio_analyzer.analyze(file_path)

        # Prepara dados de tags
        tag_data = TagData(
            title=track_info.title,
            artist=track_info.artist,
            album=track_info.album,
            year=track_info.release_date[:4] if track_info.release_date else "",
            genre=track_info.primary_genre,
            bpm=analysis.bpm_rounded,
            key=analysis.key,
            camelot=analysis.camelot,
            comment=f"Processed by DJ Playlist Automator | Camelot: {analysis.camelot}",
            artwork_url=track_info.album_art_url,
            isrc=track_info.isrc,
        )

        # Escreve tags
        self.metadata_tagger.tag_file(file_path, tag_data)

        # Organiza arquivo (renomeia e move para diretório correto)
        final_path = self.file_organizer.organize_file(
            source_file=file_path,
            artist=track_info.artist,
            title=track_info.title,
            bpm=analysis.bpm_rounded,
            key_camelot=analysis.camelot,
            genre=track_info.primary_genre,
        )

        # Adiciona ao resultado
        result.successful_tracks.append(
            ProcessedTrack(
                track_info=track_info,
                file_path=final_path,
                analysis=analysis,
                bitrate=download_result.bitrate,
                format=download_result.format,
                duration_seconds=download_result.duration_seconds,
            )
        )

    def _create_zip_package(self, playlist_name: str, result: ProcessingResult) -> Path:
        """Cria arquivo ZIP com todas as tracks.
        
        Args:
            playlist_name: Nome da playlist
            result: Resultado do processamento
            
        Returns:
            Path do arquivo ZIP criado
        """
        from utils.file_manager import sanitize_filename

        # Nome do ZIP
        zip_name = sanitize_filename(f"{playlist_name}.zip")
        zip_path = self.config.default_output_dir / zip_name

        # Cria ZIP
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
            # Adiciona cada track
            for track in result.successful_tracks:
                # Nome dentro do ZIP mantém estrutura de diretórios
                arcname = track.file_path.relative_to(self.config.default_output_dir)
                zipf.write(track.file_path, arcname=str(arcname))

            # Adiciona arquivo de resumo
            summary_file = self.config.default_output_dir / "playlist_info.txt"
            if summary_file.exists():
                zipf.write(summary_file, arcname="playlist_info.txt")

        logger.info("zip_created", path=str(zip_path), size_mb=zip_path.stat().st_size / 1024 / 1024)

        return zip_path

    def _cleanup_temp_files(self) -> None:
        """Limpa arquivos temporários."""
        import shutil

        temp_dir = self.config.default_output_dir / "temp_downloads"
        if temp_dir.exists():
            shutil.rmtree(temp_dir, ignore_errors=True)
            logger.info("temp_files_cleaned")
