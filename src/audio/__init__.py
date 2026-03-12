"""Motor de análise de áudio (BPM e Key detection)."""

from audio.analyzer import AudioAnalyzer, AudioAnalysis
from audio.camelot import to_camelot, CAMELOT_WHEEL

__all__ = ["AudioAnalyzer", "AudioAnalysis", "to_camelot", "CAMELOT_WHEEL"]
