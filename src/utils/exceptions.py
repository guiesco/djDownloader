"""Custom exceptions para o DJ Playlist Automator."""


class DJDownloaderError(Exception):
    """Exceção base para todos os erros do DJ Downloader."""

    pass


class SpotifyAPIError(DJDownloaderError):
    """Erro relacionado à API do Spotify."""

    pass


class DownloadError(DJDownloaderError):
    """Erro durante download de áudio."""

    pass


class AudioAnalysisError(DJDownloaderError):
    """Erro durante análise de áudio (BPM/Key)."""

    pass


class TaggingError(DJDownloaderError):
    """Erro durante tagging de metadados."""

    pass


class ConfigurationError(DJDownloaderError):
    """Erro de configuração (credenciais, paths, etc)."""

    pass


class ValidationError(DJDownloaderError):
    """Erro de validação de dados."""

    pass
