"""Validadores de áudio."""

from pathlib import Path
from typing import Optional
import structlog

logger = structlog.get_logger()


def validate_audio_file(file_path: Path) -> tuple[bool, Optional[str]]:
    """Valida se arquivo é áudio válido.
    
    Args:
        file_path: Caminho do arquivo
        
    Returns:
        Tupla (is_valid, error_message)
    """
    if not file_path.exists():
        return False, "Arquivo não existe"

    # Verifica extensão
    valid_extensions = {".mp3", ".flac", ".m4a", ".wav", ".ogg", ".opus"}
    if file_path.suffix.lower() not in valid_extensions:
        return False, f"Extensão inválida: {file_path.suffix}"

    # Verifica tamanho (mínimo 100KB)
    size_bytes = file_path.stat().st_size
    if size_bytes < 100_000:
        return False, f"Arquivo muito pequeno: {size_bytes} bytes"

    # Tenta ler com ffmpeg para validar
    try:
        import ffmpeg

        probe = ffmpeg.probe(str(file_path))

        # Verifica se tem stream de áudio
        audio_streams = [s for s in probe["streams"] if s["codec_type"] == "audio"]
        if not audio_streams:
            return False, "Nenhum stream de áudio encontrado"

        return True, None

    except Exception as e:
        return False, f"Erro ao validar: {e}"


def get_audio_info(file_path: Path) -> dict:
    """Extrai informações técnicas de arquivo de áudio.
    
    Args:
        file_path: Caminho do arquivo
        
    Returns:
        Dict com informações (duration, bitrate, sample_rate, codec)
    """
    try:
        import ffmpeg

        probe = ffmpeg.probe(str(file_path))
        audio_stream = next(s for s in probe["streams"] if s["codec_type"] == "audio")

        return {
            "duration": float(probe["format"].get("duration", 0)),
            "bitrate": int(audio_stream.get("bit_rate", 0)) // 1000,  # kbps
            "sample_rate": int(audio_stream.get("sample_rate", 0)),
            "codec": audio_stream.get("codec_name", "unknown"),
            "channels": audio_stream.get("channels", 0),
        }

    except Exception as e:
        logger.error("failed_to_get_audio_info", file=str(file_path), error=str(e))
        return {}
