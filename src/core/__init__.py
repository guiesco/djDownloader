"""Core do sistema - orquestração e modelos."""

from core.processor import PlaylistProcessor
from core.models import ProcessingResult, ProcessedTrack, FailedTrack

__all__ = ["PlaylistProcessor", "ProcessingResult", "ProcessedTrack", "FailedTrack"]
