"""Gerenciador de configuração."""

import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv
import structlog

from utils.exceptions import ConfigurationError

logger = structlog.get_logger()


class ConfigRepository:
    """Repositório centralizado de configuração.
    
    Carrega configurações de múltiplas fontes na seguinte ordem de prioridade:
    1. Argumentos CLI (mais alta prioridade)
    2. Variáveis de ambiente (.env)
    3. Valores padrão (mais baixa prioridade)
    """

    def __init__(self, env_file: Optional[Path] = None):
        """Inicializa repositório de configuração.
        
        Args:
            env_file: Caminho para arquivo .env (None usa .env na raiz)
        """
        # Carrega .env
        if env_file and env_file.exists():
            load_dotenv(env_file)
        else:
            load_dotenv()  # Tenta encontrar .env automaticamente

        logger.info("config_repository_initialized")

    # Spotify Configuration
    @property
    def spotify_client_id(self) -> str:
        """Spotify Client ID."""
        return os.getenv("SPOTIFY_CLIENT_ID", "")

    @property
    def spotify_client_secret(self) -> str:
        """Spotify Client Secret."""
        return os.getenv("SPOTIFY_CLIENT_SECRET", "")

    @property
    def spotify_redirect_uri(self) -> str:
        """URI de redirect para OAuth (obrigatório para acessar playlists).
        
        Normalizada (sem barra final, sem espaços) para bater exatamente com o Dashboard.
        """
        raw = os.getenv("SPOTIFY_REDIRECT_URI", "http://127.0.0.1:9090").strip()
        return raw.rstrip("/") if raw else "http://127.0.0.1:9090"

    @property
    def spotify_token_cache_path(self) -> Path:
        """Caminho do arquivo de cache do token OAuth."""
        return self.cache_dir / "spotify_oauth_token"

    # Download Configuration
    @property
    def default_format(self) -> str:
        """Formato de áudio padrão."""
        return os.getenv("DEFAULT_FORMAT", "mp3")

    @property
    def default_output_dir(self) -> Path:
        """Diretório de output padrão."""
        return Path(os.getenv("DEFAULT_OUTPUT_DIR", "./output"))

    @property
    def max_parallel_downloads(self) -> int:
        """Número máximo de downloads paralelos."""
        return int(os.getenv("MAX_PARALLEL_DOWNLOADS", "5"))

    @property
    def min_bitrate(self) -> int:
        """Bitrate mínimo aceitável em kbps."""
        return int(os.getenv("MIN_BITRATE", "256"))

    @property
    def download_timeout(self) -> int:
        """Timeout de download em segundos."""
        return int(os.getenv("DOWNLOAD_TIMEOUT", "300"))

    @property
    def max_retries(self) -> int:
        """Número máximo de tentativas de download."""
        return int(os.getenv("MAX_RETRIES", "3"))

    # Audio Analysis Configuration
    @property
    def analysis_mode(self) -> str:
        """Modo de análise de áudio."""
        return os.getenv("ANALYSIS_MODE", "balanced")

    @property
    def use_essentia(self) -> bool:
        """Se deve usar essentia para análise."""
        return os.getenv("USE_ESSENTIA", "false").lower() == "true"

    @property
    def bpm_min(self) -> int:
        """BPM mínimo válido."""
        return int(os.getenv("BPM_MIN", "60"))

    @property
    def bpm_max(self) -> int:
        """BPM máximo válido."""
        return int(os.getenv("BPM_MAX", "200"))

    # File Organization
    @property
    def organize_by(self) -> str:
        """Critério de organização de arquivos."""
        return os.getenv("ORGANIZE_BY", "genre")

    @property
    def filename_pattern(self) -> str:
        """Padrão de nome de arquivo."""
        return os.getenv("FILENAME_PATTERN", "[{bpm}] - [{key}] - {artist} - {title}")

    @property
    def create_zip(self) -> bool:
        """Se deve criar arquivo ZIP."""
        return os.getenv("CREATE_ZIP", "true").lower() == "true"

    # Logging Configuration
    @property
    def log_level(self) -> str:
        """Nível de logging."""
        return os.getenv("LOG_LEVEL", "INFO")

    @property
    def log_file(self) -> Path:
        """Arquivo de log."""
        return Path(os.getenv("LOG_FILE", "djdownloader.log"))

    @property
    def log_format(self) -> str:
        """Formato de log."""
        return os.getenv("LOG_FORMAT", "json")

    # Advanced
    @property
    def enable_cache(self) -> bool:
        """Se cache está habilitado."""
        return os.getenv("ENABLE_CACHE", "true").lower() == "true"

    @property
    def cache_dir(self) -> Path:
        """Diretório de cache."""
        return Path(os.getenv("CACHE_DIR", ".cache"))

    @property
    def cleanup_temp_files(self) -> bool:
        """Se deve limpar arquivos temporários."""
        return os.getenv("CLEANUP_TEMP_FILES", "true").lower() == "true"

    def validate_spotify_credentials(self) -> None:
        """Valida se credenciais do Spotify estão configuradas.
        
        Raises:
            ConfigurationError: Se credenciais não estão configuradas
        """
        if not self.spotify_client_id or not self.spotify_client_secret:
            raise ConfigurationError(
                "Credenciais do Spotify não configuradas.\n\n"
                "Configure as seguintes variáveis no arquivo .env:\n"
                "  SPOTIFY_CLIENT_ID=seu_client_id\n"
                "  SPOTIFY_CLIENT_SECRET=seu_client_secret\n\n"
                "Veja o README para instruções de como obter credenciais."
            )

    def get_summary(self) -> dict:
        """Retorna resumo da configuração atual.
        
        Returns:
            Dicionário com configurações
        """
        return {
            "spotify": {
                "client_id": self.spotify_client_id[:8] + "..." if self.spotify_client_id else "NOT SET",
                "client_secret": "***" if self.spotify_client_secret else "NOT SET",
            },
            "download": {
                "format": self.default_format,
                "output_dir": str(self.default_output_dir),
                "max_parallel": self.max_parallel_downloads,
                "min_bitrate": self.min_bitrate,
                "timeout": self.download_timeout,
            },
            "analysis": {
                "mode": self.analysis_mode,
                "use_essentia": self.use_essentia,
                "bpm_range": f"{self.bpm_min}-{self.bpm_max}",
            },
            "organization": {
                "organize_by": self.organize_by,
                "create_zip": self.create_zip,
            },
            "logging": {
                "level": self.log_level,
                "file": str(self.log_file),
                "format": self.log_format,
            },
        }
