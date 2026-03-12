"""Setup de logging estruturado."""

import sys
from pathlib import Path
import structlog
from structlog.processors import JSONRenderer, KeyValueRenderer
from structlog.stdlib import add_log_level, add_logger_name


def setup_logging(log_level: str = "INFO", log_file: Path = None, log_format: str = "json") -> None:
    """Configura logging estruturado com structlog.
    
    Args:
        log_level: Nível de log (DEBUG, INFO, WARNING, ERROR)
        log_file: Arquivo para logs (None = sem arquivo)
        log_format: Formato ('json' ou 'text')
    """
    # Processadores comuns
    processors = [
        structlog.contextvars.merge_contextvars,
        add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
    ]

    # Renderer baseado no formato
    if log_format == "json":
        renderer = JSONRenderer()
    else:
        renderer = KeyValueRenderer(key_order=["timestamp", "level", "event"])

    processors.append(renderer)

    # Configuração
    structlog.configure(
        processors=processors,
        wrapper_class=structlog.make_filtering_bound_logger(
            getattr(structlog.stdlib.logging, log_level.upper(), structlog.stdlib.logging.INFO)
        ),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(file=sys.stdout),
        cache_logger_on_first_use=True,
    )

    # Se log_file especificado, configura também
    if log_file:
        import logging

        file_handler = logging.FileHandler(str(log_file))
        file_handler.setLevel(getattr(logging, log_level.upper()))

        logging.basicConfig(
            format="%(message)s",
            handlers=[file_handler],
            level=getattr(logging, log_level.upper()),
        )
