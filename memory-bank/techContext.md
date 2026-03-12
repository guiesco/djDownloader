# Tech Context: DJ Playlist Automator

## Stack Tecnológico

### Linguagem: Python 3.10+
**Por quê Python?**
- Ecossistema rico de bibliotecas de áudio (librosa, essentia)
- Bindings para ferramentas DSP (aubio, ffmpeg)
- CLI frameworks maduros (click, typer)
- Rápido para prototipagem e desenvolvimento

**Versão Mínima**: 3.10 (features necessárias: match/case, type hints melhorados)

## Dependências Core

### 1. API e Networking
```python
# Spotify API
spotipy==2.23.0
# Cliente HTTP assíncrono
aiohttp==3.9.0
# Retry logic
tenacity==8.2.3
```

**spotipy**: Cliente oficial Python para API Spotify
- OAuth2 Client Credentials Flow
- Rate limiting automático
- Cache de tokens

### 2. Download de Áudio
```python
# YouTube e multi-platform
yt-dlp==2024.3.10
# Spotify-focused downloader
spotdl==4.2.0
```

**yt-dlp**: Fork mantido do youtube-dl
- Suporta 1000+ sites
- Extração de melhor qualidade disponível
- Progress hooks para tracking

**spotdl**: Wrapper especializado
- Busca no YouTube baseada em metadados Spotify
- Melhor match de tracks
- Fallback automático

### 3. Processamento de Áudio
```python
# DSP e análise
librosa==0.10.1
# Dependências de librosa
numpy==1.24.0
scipy==1.11.0
# Audio I/O
soundfile==0.12.1
# FFmpeg wrapper
ffmpeg-python==0.2.0
```

**librosa**: Biblioteca principal para análise
- `librosa.beat.beat_track()`: Detecção de BPM
- `librosa.feature.chroma_cqt()`: Detecção de pitch/key
- `librosa.load()`: Carregamento de áudio

**Opcional - Análise Avançada**:
```python
# ML-powered audio analysis (opcional, mais preciso)
essentia-tensorflow==2.1b6.dev1034
```

### 4. Metadata Tagging
```python
# Manipulação de tags ID3/FLAC/etc
mutagen==1.47.0
# Processamento de imagens (capas)
Pillow==10.2.0
```

**mutagen**: Biblioteca universal de tagging
- Suporte: MP3 (ID3v2.4), FLAC, M4A, OGG
- Read/write de todos os campos
- Embedding de imagens

### 5. CLI Framework
```python
# CLI framework
click==8.1.7
# Progress bars e UI
rich==13.7.0
# Alternative: tqdm==4.66.1
```

**click**: Framework CLI profissional
- Decorators para comandos
- Validação automática de argumentos
- Help generation

**rich**: Terminal UI moderna
- Progress bars avançadas
- Tabelas formatadas
- Syntax highlighting
- Logging colorido

### 6. Utilities
```python
# Environment variables
python-dotenv==1.0.0
# File operations
pathlib (built-in)
# Serialization
pydantic==2.5.0
# Logging
structlog==24.1.0
```

## Dependências Externas (Sistema)

### FFmpeg
**Obrigatório**: Processamento de áudio baixo nível

**Instalação**:
```bash
# macOS
brew install ffmpeg

# Ubuntu/Debian
sudo apt install ffmpeg libavcodec-extra

# Windows
# Baixar de https://ffmpeg.org/download.html
```

**Uso**: Conversão de formatos, extração de bitrate
```python
import ffmpeg
probe = ffmpeg.probe(audio_file)
bitrate = int(probe['format']['bit_rate']) // 1000  # kbps
```

### libsndfile (para soundfile)
**Instalação**:
```bash
# macOS
brew install libsndfile

# Ubuntu/Debian
sudo apt install libsndfile1
```

## Estrutura do Código

### Layout de Diretórios
```
DJDownloader/
├── src/
│   ├── __init__.py
│   ├── cli.py                    # Entry point
│   ├── spotify/
│   │   ├── __init__.py
│   │   ├── client.py            # Spotify API client
│   │   └── models.py            # Data models
│   ├── downloaders/
│   │   ├── __init__.py
│   │   ├── base.py              # Abstract base
│   │   ├── ytdlp_downloader.py
│   │   ├── spotdl_downloader.py
│   │   └── manager.py           # Orchestration
│   ├── audio/
│   │   ├── __init__.py
│   │   ├── analyzer.py          # BPM/Key detection
│   │   ├── camelot.py           # Key conversion
│   │   └── validators.py        # Audio quality checks
│   ├── metadata/
│   │   ├── __init__.py
│   │   ├── tagger.py            # ID3/FLAC tagging
│   │   └── models.py            # Tag data structures
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── config.py            # Configuration management
│   │   ├── file_manager.py      # File operations
│   │   ├── logger.py            # Logging setup
│   │   └── exceptions.py        # Custom exceptions
│   └── core/
│       ├── __init__.py
│       ├── processor.py         # Main pipeline
│       └── models.py            # Shared models
├── tests/
│   ├── unit/
│   ├── integration/
│   └── fixtures/
├── memory-bank/                  # Documentation
├── .env.example
├── requirements.txt
├── requirements-dev.txt          # Dev dependencies
├── setup.py
├── pyproject.toml               # Modern Python packaging
├── README.md
└── .cursorrules
```

## Configuration Management

### Environment Variables (.env)
```bash
# Spotify API
SPOTIFY_CLIENT_ID=your_client_id_here
SPOTIFY_CLIENT_SECRET=your_secret_here

# Processing Options
DEFAULT_FORMAT=mp3
DEFAULT_OUTPUT_DIR=./output
MAX_PARALLEL_DOWNLOADS=5
ANALYSIS_MODE=balanced  # fast|balanced|accurate

# Logging
LOG_LEVEL=INFO
LOG_FILE=djdownloader.log
```

### Configuration File (config.yaml)
```yaml
spotify:
  client_id: ${SPOTIFY_CLIENT_ID}
  client_secret: ${SPOTIFY_CLIENT_SECRET}
  
download:
  sources:
    - spotdl
    - ytdlp
  quality:
    min_bitrate: 320  # kbps
    preferred_format: mp3
  timeout: 300  # seconds
  max_retries: 3

audio:
  analysis:
    mode: balanced
    use_essentia: false
  bpm:
    range: [60, 200]
    round: true
  key:
    use_camelot: true

output:
  organize_by: genre
  filename_pattern: "[{bpm}] - {key} - {artist} - {title}"
  create_zip: true
  
logging:
  level: INFO
  format: json
  file: djdownloader.log
```

## Development Setup

### requirements.txt (Production)
```txt
# Core
spotipy==2.23.0
yt-dlp==2024.3.10
spotdl==4.2.0

# Audio Processing
librosa==0.10.1
numpy==1.24.0
scipy==1.11.0
soundfile==0.12.1
ffmpeg-python==0.2.0

# Metadata
mutagen==1.47.0
Pillow==10.2.0

# CLI & UI
click==8.1.7
rich==13.7.0

# Utilities
python-dotenv==1.0.0
pydantic==2.5.0
structlog==24.1.0
aiohttp==3.9.0
tenacity==8.2.3

# Optional (better analysis)
# essentia-tensorflow==2.1b6.dev1034
```

### requirements-dev.txt (Development)
```txt
-r requirements.txt

# Testing
pytest==7.4.3
pytest-cov==4.1.0
pytest-asyncio==0.21.1
pytest-mock==3.12.0

# Code Quality
black==23.12.1
ruff==0.1.9
mypy==1.8.0
isort==5.13.2

# Documentation
mkdocs==1.5.3
mkdocs-material==9.5.3
```

### setup.py
```python
from setuptools import setup, find_packages

setup(
    name="djdownloader",
    version="1.0.0",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        "spotipy>=2.23.0",
        "yt-dlp>=2024.3.0",
        "spotdl>=4.2.0",
        "librosa>=0.10.1",
        "mutagen>=1.47.0",
        "click>=8.1.7",
        "rich>=13.7.0",
        "python-dotenv>=1.0.0",
    ],
    entry_points={
        "console_scripts": [
            "djdownloader=cli:main",
        ],
    },
    python_requires=">=3.10",
)
```

## Technical Constraints

### Performance Limits
- **Concurrent Downloads**: Max 5 simultâneos (limitado por I/O)
- **Memory Usage**: ~500MB RAM para playlist de 100 tracks
- **Disk Space**: ~10MB/track (MP3) ou ~50MB/track (FLAC)
- **Processing Time**: ~15-20s por track (download + análise)

### API Rate Limits
- **Spotify API**: 
  - Client Credentials: sem rate limit oficial
  - Recomendado: max 100 requests/min
- **YouTube (via yt-dlp)**:
  - Sem rate limit oficial, mas throttling pode ocorrer
  - Usar --sleep-interval para evitar bans

### Audio Analysis Constraints
- **BPM Detection**:
  - Range: 60-200 BPM (música típica)
  - Precisão: ±2 BPM (librosa)
  - Gêneros problemáticos: Dubstep (half-time), Drum & Bass (pode dobrar)
- **Key Detection**:
  - Precisão: 85-90% (librosa chroma)
  - Precisão: 95%+ (essentia-tensorflow, mais lento)
  - Falha em: músicas sem tonalidade clara, atonal

## Testing Strategy

### Unit Tests
```python
# tests/unit/test_camelot.py
import pytest
from audio.camelot import to_camelot

def test_major_key_conversion():
    assert to_camelot("C Major") == "8B"
    assert to_camelot("G Major") == "9B"

def test_minor_key_conversion():
    assert to_camelot("A Minor") == "8A"
    assert to_camelot("E Minor") == "9A"

def test_invalid_key():
    assert to_camelot("X Major") == "Unknown"
```

### Integration Tests
```python
# tests/integration/test_pipeline.py
import pytest
from core.processor import PlaylistProcessor

@pytest.mark.integration
def test_full_pipeline_short_playlist(test_config, mock_spotify):
    processor = PlaylistProcessor(test_config)
    result = processor.process("spotify:playlist:test123")
    
    assert result.success_rate > 0.9
    assert len(result.successful_tracks) > 0
    assert result.output_path.exists()
```

### Test Fixtures
```python
# tests/fixtures/audio.py
import numpy as np
from scipy.io import wavfile

@pytest.fixture
def sample_audio_file(tmp_path):
    """Cria arquivo WAV de teste com 120 BPM"""
    sample_rate = 44100
    duration = 10  # segundos
    frequency = 440  # A4
    
    t = np.linspace(0, duration, sample_rate * duration)
    audio = np.sin(2 * np.pi * frequency * t)
    
    file_path = tmp_path / "test_120bpm.wav"
    wavfile.write(file_path, sample_rate, audio.astype(np.float32))
    
    return file_path
```

## Security Considerations

### 1. Credential Management
- **NUNCA** commitar .env com credenciais reais
- Usar .env.example como template
- Validar credenciais no startup

### 2. File System Safety
- Sanitizar nomes de arquivo (remover caracteres especiais)
- Validar paths para evitar directory traversal
- Usar temporary directories para downloads

### 3. Network Safety
- Timeout em todas as requests
- Validar URLs antes de acessar
- Rate limiting para evitar ban

## Deployment

### Instalação Local
```bash
# 1. Clone
git clone https://github.com/user/djdownloader.git
cd djdownloader

# 2. Virtual Environment
python3.10 -m venv venv
source venv/bin/activate  # ou venv\Scripts\activate no Windows

# 3. Dependências
pip install -r requirements.txt

# 4. FFmpeg
brew install ffmpeg  # ou equivalente

# 5. Configuração
cp .env.example .env
# Editar .env com suas credenciais

# 6. Testar
djdownloader config test
```

### Distribuição (PyPI - Futuro)
```bash
pip install djdownloader
djdownloader config setup
djdownloader process <url>
```

## Compatibilidade

### Sistemas Operacionais
- ✅ **macOS**: 11+ (Big Sur+)
- ✅ **Linux**: Ubuntu 20.04+, Debian 11+
- ✅ **Windows**: 10+ (WSL2 recomendado)

### Python Versions
- ✅ **3.10**: Full support
- ✅ **3.11**: Full support
- ✅ **3.12**: Full support
- ❌ **3.9**: Não suportado (falta match/case)

### Architectures
- ✅ **x86_64**: Full support
- ✅ **ARM64** (M1/M2 Mac): Full support
- ⚠️ **ARM32** (Raspberry Pi): Limitado (essentia não disponível)
