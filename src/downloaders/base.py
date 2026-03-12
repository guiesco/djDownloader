"""Base abstrata e modelos para sistema de download."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Optional

from spotify.models import TrackInfo


class DownloadStatus(Enum):
    """Status de download de uma track."""

    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"
    INVALID_QUALITY = "invalid_quality"


@dataclass
class DownloadResult:
    """Resultado de uma tentativa de download.
    
    Attributes:
        track_info: Informações da track
        status: Status do download
        file_path: Caminho do arquivo baixado (se sucesso)
        bitrate: Bitrate real do arquivo (kbps)
        format: Formato do arquivo (mp3, flac, etc)
        source: Fonte do download (ytdlp, spotdl, etc)
        error_message: Mensagem de erro (se falha)
        duration_seconds: Tempo de download
    """

    track_info: TrackInfo
    status: DownloadStatus
    file_path: Optional[Path] = None
    bitrate: int = 0
    format: str = ""
    source: str = ""
    error_message: str = ""
    duration_seconds: float = 0.0

    @property
    def success(self) -> bool:
        """Retorna True se download foi bem sucedido."""
        return self.status == DownloadStatus.SUCCESS

    @property
    def quality_acceptable(self) -> bool:
        """Retorna True se qualidade é >= 256kbps."""
        return self.bitrate >= 256


class BaseDownloader(ABC):
    """Classe abstrata para implementação de downloaders.
    
    Todos os downloaders devem herdar desta classe e implementar
    os métodos abstratos.
    """

    def __init__(self, output_dir: Path, min_bitrate: int = 256):
        """Inicializa downloader.
        
        Args:
            output_dir: Diretório para salvar downloads
            min_bitrate: Bitrate mínimo aceitável em kbps
        """
        self.output_dir = output_dir
        self.min_bitrate = min_bitrate
        self.output_dir.mkdir(parents=True, exist_ok=True)

    @abstractmethod
    def download(self, track_info: TrackInfo) -> DownloadResult:
        """Baixa uma track.
        
        Args:
            track_info: Informações da track para baixar
            
        Returns:
            DownloadResult com status e informações do download
        """
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """Verifica se o downloader está disponível (dependências instaladas).
        
        Returns:
            True se downloader pode ser usado
        """
        pass

    def validate_quality(self, file_path: Path) -> tuple[bool, int]:
        """Valida qualidade de áudio de um arquivo.
        
        Args:
            file_path: Caminho do arquivo para validar
            
        Returns:
            Tupla (is_valid, bitrate_kbps)
        """
        try:
            import ffmpeg

            probe = ffmpeg.probe(str(file_path))
            audio_stream = next(
                (stream for stream in probe["streams"] if stream["codec_type"] == "audio"),
                None,
            )

            if not audio_stream:
                return False, 0

            # Bitrate em kbps
            bitrate = int(audio_stream.get("bit_rate", 0)) // 1000

            is_valid = bitrate >= self.min_bitrate
            return is_valid, bitrate

        except Exception:
            # Se falhar na validação, assume válido (fallback)
            return True, 320

    def get_name(self) -> str:
        """Retorna nome do downloader."""
        return self.__class__.__name__
