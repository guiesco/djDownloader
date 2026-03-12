# System Patterns: DJ Playlist Automator

## Arquitetura Geral

### Padrão: Pipeline de Processamento
O sistema segue um padrão de **pipeline linear** onde cada estágio processa dados e passa para o próximo:

```mermaid
flowchart LR
    Input[URL Input] --> SpotifyAPI[Spotify Extractor]
    SpotifyAPI --> DownloadQueue[Download Queue]
    DownloadQueue --> AudioFiles[Audio Files]
    AudioFiles --> Analyzer[Audio Analyzer]
    Analyzer --> Tagger[Metadata Tagger]
    Tagger --> Organizer[File Organizer]
    Organizer --> Packager[ZIP Packager]
    Packager --> Output[Final Output]
```

Cada componente é **isolado e testável**, com interfaces bem definidas.

## Padrões de Design

### 1. Strategy Pattern - Downloaders
**Problema**: Múltiplas fontes de download com diferentes APIs.

**Solução**: Interface abstrata com implementações concretas:

```python
# base.py
class BaseDownloader(ABC):
    @abstractmethod
    def download(self, track_info: TrackInfo) -> DownloadResult:
        pass
    
    @abstractmethod
    def validate_quality(self, file_path: str) -> bool:
        pass

# Implementações concretas
class SpotDLDownloader(BaseDownloader): ...
class YTDLPDownloader(BaseDownloader): ...
```

**Chain of Responsibility**: Manager tenta cada downloader em sequência:
```python
class DownloadManager:
    def __init__(self):
        self.downloaders = [
            SpotDLDownloader(),
            YTDLPDownloader()
        ]
    
    def download_with_fallback(self, track_info):
        for downloader in self.downloaders:
            try:
                result = downloader.download(track_info)
                if result.success:
                    return result
            except Exception as e:
                logger.warning(f"{downloader} failed: {e}")
        return FailedResult()
```

### 2. Factory Pattern - Audio Analyzers
**Problema**: Diferentes métodos de análise (rápido vs preciso).

**Solução**: Factory que cria analyzer apropriado:
```python
class AudioAnalyzerFactory:
    @staticmethod
    def create(mode: str) -> AudioAnalyzer:
        if mode == "fast":
            return FastAnalyzer(use_essentia=False)
        elif mode == "balanced":
            return BalancedAnalyzer()
        elif mode == "accurate":
            return AccurateAnalyzer(use_essentia=True)
```

### 3. Repository Pattern - Configuration
**Problema**: Configurações em múltiplos locais (.env, CLI args, config file).

**Solução**: Single source of truth:
```python
class ConfigRepository:
    def __init__(self):
        self._load_from_env()
        self._load_from_file()
    
    def get(self, key: str, default=None):
        # Prioridade: CLI args > config file > .env > default
        return self._resolve_priority(key, default)
```

### 4. Observer Pattern - Progress Tracking
**Problema**: Múltiplos componentes precisam reportar progresso.

**Solução**: Event system:
```python
class ProgressTracker:
    def __init__(self):
        self.observers = []
    
    def subscribe(self, observer):
        self.observers.append(observer)
    
    def notify(self, event: ProgressEvent):
        for observer in self.observers:
            observer.update(event)

# CLI usa para atualizar progress bars
progress_tracker.subscribe(CLIProgressBar())
```

## Estrutura de Dados

### TrackInfo (DTO)
```python
@dataclass
class TrackInfo:
    """Data Transfer Object para informações de track"""
    title: str
    artist: str
    album: str
    duration_ms: int
    spotify_id: str
    isrc: Optional[str]
    genres: List[str]
    release_date: str
    album_art_url: str
    
    def search_query(self) -> str:
        """Gera query otimizada para busca"""
        return f"{self.artist} - {self.title}"
```

### AudioAnalysis (Result Object)
```python
@dataclass
class AudioAnalysis:
    bpm: float
    key: str  # Musical key (ex: "C Minor")
    camelot: str  # Camelot code (ex: "5A")
    confidence: float  # 0-1
    detected_genre: Optional[str]
    energy: float  # 0-1
    
    @property
    def bpm_rounded(self) -> int:
        return round(self.bpm)
```

### ProcessingResult (Aggregate)
```python
@dataclass
class ProcessingResult:
    successful_tracks: List[ProcessedTrack]
    failed_tracks: List[FailedTrack]
    total_duration_ms: int
    output_path: Path
    
    @property
    def success_rate(self) -> float:
        total = len(self.successful_tracks) + len(self.failed_tracks)
        return len(self.successful_tracks) / total if total > 0 else 0.0
```

## Padrões de Concorrência

### Processamento Paralelo
```python
from concurrent.futures import ThreadPoolExecutor, as_completed

class ParallelDownloader:
    def __init__(self, max_workers=5):
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
    
    def download_all(self, tracks: List[TrackInfo]):
        futures = {
            self.executor.submit(self._download_single, track): track
            for track in tracks
        }
        
        for future in as_completed(futures):
            track = futures[future]
            try:
                result = future.result()
                yield result
            except Exception as e:
                yield FailedResult(track, error=str(e))
```

### Async para I/O Bound Operations
```python
import asyncio
import aiohttp

class SpotifyAsyncClient:
    async def fetch_playlist_tracks(self, playlist_id: str):
        async with aiohttp.ClientSession() as session:
            tasks = [
                self._fetch_track(session, track_id)
                for track_id in track_ids
            ]
            return await asyncio.gather(*tasks)
```

## Padrões de Error Handling

### 1. Retry com Backoff Exponencial
```python
def retry_with_backoff(func, max_attempts=3, base_delay=1):
    for attempt in range(max_attempts):
        try:
            return func()
        except RetryableError as e:
            if attempt == max_attempts - 1:
                raise
            delay = base_delay * (2 ** attempt)
            time.sleep(delay)
```

### 2. Graceful Degradation
```python
def analyze_audio(file_path: str) -> AudioAnalysis:
    try:
        # Tenta análise completa
        return full_analysis(file_path)
    except EssentiaNotAvailableError:
        logger.warning("Essentia not available, falling back to librosa")
        return librosa_analysis(file_path)
    except Exception as e:
        logger.error(f"Analysis failed: {e}")
        return default_analysis()  # Valores padrão
```

### 3. Fail Fast vs Fail Safe
```python
# Fail Fast: Para execução se credenciais inválidas
def validate_spotify_credentials():
    if not self.client_id or not self.client_secret:
        raise ConfigurationError("Spotify credentials not configured")

# Fail Safe: Continua mesmo se uma track falhar
def process_playlist(tracks):
    results = []
    for track in tracks:
        try:
            result = process_track(track)
            results.append(result)
        except Exception as e:
            logger.error(f"Track failed: {track.title} - {e}")
            continue  # Não para a playlist inteira
    return results
```

## Padrões de File Management

### Temporary Files com Context Manager
```python
from contextlib import contextmanager
import tempfile
import shutil

@contextmanager
def temporary_workspace():
    """Cria workspace temporário e limpa ao final"""
    temp_dir = tempfile.mkdtemp(prefix="djdownloader_")
    try:
        yield Path(temp_dir)
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

# Uso
with temporary_workspace() as workspace:
    download_to(workspace / "downloads")
    process_files(workspace / "downloads")
    # Cleanup automático ao sair do contexto
```

### Safe File Operations
```python
def safe_rename(source: Path, dest: Path):
    """Renomeia arquivo com validação"""
    # Sanitiza nome
    dest = sanitize_filename(dest)
    
    # Evita sobrescrever
    if dest.exists():
        dest = find_unique_filename(dest)
    
    # Garante diretório existe
    dest.parent.mkdir(parents=True, exist_ok=True)
    
    # Renomeia com fallback
    try:
        source.rename(dest)
    except OSError:
        shutil.copy2(source, dest)
        source.unlink()
    
    return dest
```

## Padrões de Logging

### Structured Logging
```python
import logging
import structlog

# Configuração
structlog.configure(
    processors=[
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer()
    ]
)

logger = structlog.get_logger()

# Uso com contexto
logger.info("track_downloaded", 
            track_id=track.spotify_id,
            artist=track.artist,
            duration_ms=elapsed_ms,
            bitrate=bitrate)
```

### Multiple Log Destinations
```python
class DualLogger:
    """Loga para console (formatado) e arquivo (JSON)"""
    def __init__(self):
        self.console_logger = self._setup_console()
        self.file_logger = self._setup_file()
    
    def info(self, message, **kwargs):
        # Console: formato bonito para humanos
        self.console_logger.info(f"✓ {message}")
        # Arquivo: JSON estruturado para parsing
        self.file_logger.info(message, **kwargs)
```

## Padrões de Testing

### Test Doubles
```python
# Mock para Spotify API
class MockSpotifyClient:
    def get_playlist_tracks(self, playlist_id):
        return [
            TrackInfo(title="Test Song", artist="Test Artist", ...)
        ]

# Fake para File System
class FakeFileSystem:
    def __init__(self):
        self.files = {}
    
    def write(self, path, content):
        self.files[path] = content
    
    def read(self, path):
        return self.files.get(path)
```

### Integration Tests com Fixtures
```python
@pytest.fixture
def sample_audio_file():
    """Cria arquivo de áudio real para testes"""
    file_path = create_sine_wave_audio(
        frequency=440,  # A4
        duration_seconds=5,
        sample_rate=44100
    )
    yield file_path
    file_path.unlink()

def test_bpm_detection(sample_audio_file):
    analyzer = AudioAnalyzer()
    result = analyzer.analyze(sample_audio_file)
    assert 119 <= result.bpm <= 121  # Tolerância ±1 BPM
```

## Dependency Injection

### Manual DI (Simple)
```python
class PlaylistProcessor:
    def __init__(
        self,
        spotify_client: SpotifyClient,
        download_manager: DownloadManager,
        audio_analyzer: AudioAnalyzer,
        metadata_tagger: MetadataTagger
    ):
        self.spotify = spotify_client
        self.downloader = download_manager
        self.analyzer = audio_analyzer
        self.tagger = metadata_tagger
    
    def process(self, playlist_url: str):
        tracks = self.spotify.get_playlist_tracks(playlist_url)
        # ...

# Factory para criar com dependências corretas
def create_processor(config: Config) -> PlaylistProcessor:
    return PlaylistProcessor(
        spotify_client=SpotifyClient(
            client_id=config.spotify_client_id,
            client_secret=config.spotify_client_secret
        ),
        download_manager=DownloadManager(config.download_dir),
        audio_analyzer=AudioAnalyzerFactory.create(config.analysis_mode),
        metadata_tagger=MetadataTagger()
    )
```

## Camelot Wheel Mapping

### Sistema de Conversão
```python
# Mapeamento completo Musical Key → Camelot
CAMELOT_WHEEL = {
    'C Major': '8B',    'A Minor': '8A',
    'G Major': '9B',    'E Minor': '9A',
    'D Major': '10B',   'B Minor': '10A',
    'A Major': '11B',   'F# Minor': '11A',
    'E Major': '12B',   'C# Minor': '12A',
    'B Major': '1B',    'G# Minor': '1A',
    'F# Major': '2B',   'D# Minor': '2A',
    'Db Major': '3B',   'Bb Minor': '3A',
    'Ab Major': '4B',   'F Minor': '4A',
    'Eb Major': '5B',   'C Minor': '5A',
    'Bb Major': '6B',   'G Minor': '6A',
    'F Major': '7B',    'D Minor': '7A',
}

def to_camelot(musical_key: str) -> str:
    """Converte key musical para código Camelot"""
    return CAMELOT_WHEEL.get(musical_key, 'Unknown')
```

## Princípios SOLID Aplicados

1. **Single Responsibility**: Cada classe tem um único propósito
   - `SpotifyClient`: Apenas comunicação com API
   - `AudioAnalyzer`: Apenas análise de áudio
   - `MetadataTagger`: Apenas manipulação de tags

2. **Open/Closed**: Extensível via herança/interfaces
   - `BaseDownloader` pode ter novas implementações sem modificar código existente

3. **Liskov Substitution**: Subclasses são intercambiáveis
   - Qualquer `BaseDownloader` funciona no `DownloadManager`

4. **Interface Segregation**: Interfaces específicas
   - `Downloadable`, `Analyzable`, `Taggable` separados

5. **Dependency Inversion**: Depende de abstrações
   - `PlaylistProcessor` depende de interfaces, não implementações concretas
