"""Fixtures para testes."""

import pytest
from pathlib import Path
import numpy as np
from scipy.io import wavfile


@pytest.fixture
def temp_audio_file(tmp_path: Path) -> Path:
    """Cria arquivo de áudio temporário para testes.
    
    Gera um arquivo WAV simples com tom puro (440 Hz).
    """
    sample_rate = 44100
    duration = 5  # segundos
    frequency = 440  # A4

    # Gera sinal de áudio
    t = np.linspace(0, duration, sample_rate * duration)
    audio = np.sin(2 * np.pi * frequency * t)

    # Normaliza para int16
    audio = (audio * 32767).astype(np.int16)

    # Salva arquivo
    file_path = tmp_path / "test_audio.wav"
    wavfile.write(str(file_path), sample_rate, audio)

    return file_path


@pytest.fixture
def mock_track_info():
    """Cria TrackInfo mock para testes."""
    from src.spotify.models import TrackInfo

    return TrackInfo(
        title="Test Song",
        artist="Test Artist",
        artists=["Test Artist"],
        album="Test Album",
        duration_ms=180000,  # 3 minutos
        spotify_id="test123",
        spotify_uri="spotify:track:test123",
        isrc="USTEST1234567",
        genres=["Electronic", "House"],
        release_date="2024-01-01",
        album_art_url="https://example.com/art.jpg",
        popularity=75,
    )


@pytest.fixture
def config_repository():
    """Cria ConfigRepository mock para testes."""
    from src.utils.config import ConfigRepository
    import os

    # Set mock environment variables
    os.environ["SPOTIFY_CLIENT_ID"] = "test_client_id"
    os.environ["SPOTIFY_CLIENT_SECRET"] = "test_client_secret"

    return ConfigRepository()
