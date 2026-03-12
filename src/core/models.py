"""Modelos de dados core do sistema."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from spotify.models import TrackInfo
from audio.analyzer import AudioAnalysis


@dataclass
class ProcessedTrack:
    """Track processada com sucesso.
    
    Attributes:
        track_info: Informações da track do Spotify
        file_path: Caminho do arquivo final
        analysis: Resultado da análise de áudio
        bitrate: Bitrate do arquivo (kbps)
        format: Formato do arquivo
        duration_seconds: Tempo de processamento
    """

    track_info: TrackInfo
    file_path: Path
    analysis: AudioAnalysis
    bitrate: int
    format: str
    duration_seconds: float


@dataclass
class FailedTrack:
    """Track que falhou no processamento.
    
    Attributes:
        track_info: Informações da track
        error_message: Mensagem de erro
        stage: Estágio onde falhou (download, analysis, tagging)
    """

    track_info: TrackInfo
    error_message: str
    stage: str


@dataclass
class ProcessingResult:
    """Resultado do processamento de uma playlist.
    
    Attributes:
        successful_tracks: Tracks processadas com sucesso
        failed_tracks: Tracks que falharam
        total_duration_seconds: Tempo total de processamento
        output_path: Path do diretório de output
        zip_path: Path do arquivo ZIP (se criado)
    """

    successful_tracks: list[ProcessedTrack] = field(default_factory=list)
    failed_tracks: list[FailedTrack] = field(default_factory=list)
    total_duration_seconds: float = 0.0
    output_path: Optional[Path] = None
    zip_path: Optional[Path] = None

    @property
    def total_tracks(self) -> int:
        """Total de tracks processadas (sucesso + falhas)."""
        return len(self.successful_tracks) + len(self.failed_tracks)

    @property
    def success_rate(self) -> float:
        """Taxa de sucesso (0-1)."""
        if self.total_tracks == 0:
            return 0.0
        return len(self.successful_tracks) / self.total_tracks

    @property
    def success_percentage(self) -> float:
        """Taxa de sucesso em porcentagem."""
        return self.success_rate * 100

    @property
    def average_bpm(self) -> float:
        """BPM médio das tracks processadas."""
        if not self.successful_tracks:
            return 0.0
        return sum(t.analysis.bpm for t in self.successful_tracks) / len(self.successful_tracks)

    def get_summary(self) -> dict:
        """Retorna resumo do processamento.
        
        Returns:
            Dicionário com estatísticas
        """
        return {
            "total_tracks": self.total_tracks,
            "successful": len(self.successful_tracks),
            "failed": len(self.failed_tracks),
            "success_rate": f"{self.success_percentage:.1f}%",
            "average_bpm": round(self.average_bpm),
            "total_duration": f"{self.total_duration_seconds:.1f}s",
            "output_path": str(self.output_path) if self.output_path else None,
            "zip_path": str(self.zip_path) if self.zip_path else None,
        }
