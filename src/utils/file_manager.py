"""Gerenciador de arquivos e organização."""

import re
import shutil
import unicodedata
from pathlib import Path
from typing import Optional
import structlog

logger = structlog.get_logger()


def sanitize_filename(filename: str, max_length: int = 200) -> str:
    """Sanitiza nome de arquivo removendo caracteres inválidos.
    
    Args:
        filename: Nome do arquivo original
        max_length: Tamanho máximo do nome
        
    Returns:
        Nome sanitizado
        
    Examples:
        >>> sanitize_filename("Artist: Song/Name?")
        'Artist Song Name'
        >>> sanitize_filename("A" * 300)
        'AAA...' # truncado para 200 caracteres
    """
    # Normaliza Unicode (NFC) para evitar diferenças NFD no macOS
    sanitized = unicodedata.normalize("NFC", filename)
    # Remove caracteres inválidos
    # Windows: < > : " / \ | ? *
    # macOS/Linux: /
    invalid_chars = r'[<>:"/\\|?*]'
    sanitized = re.sub(invalid_chars, "", sanitized)

    # Remove múltiplos espaços
    sanitized = re.sub(r"\s+", " ", sanitized)

    # Remove espaços nas bordas
    sanitized = sanitized.strip()

    # Remove pontos e espaços no final (problemas no Windows)
    sanitized = sanitized.rstrip(". ")

    # Limita tamanho
    if len(sanitized) > max_length:
        # Mantém extensão se existir
        if "." in sanitized:
            name, ext = sanitized.rsplit(".", 1)
            max_name_length = max_length - len(ext) - 1
            sanitized = f"{name[:max_name_length]}.{ext}"
        else:
            sanitized = sanitized[:max_length]

    # Se ficou vazio, usa nome padrão
    if not sanitized:
        sanitized = "unnamed"

    return sanitized


class FileOrganizer:
    """Organizador de arquivos por gênero musical com renomeação."""

    def __init__(self, output_dir: Path, organize_by: str = "genre"):
        """Inicializa organizador.
        
        Args:
            output_dir: Diretório base para organização
            organize_by: Critério de organização ('genre', 'bpm', 'key', 'flat')
        """
        self.output_dir = output_dir
        self.organize_by = organize_by
        self.output_dir.mkdir(parents=True, exist_ok=True)

        logger.info("file_organizer_initialized", output_dir=str(output_dir), organize_by=organize_by)

    def organize_file(
        self,
        source_file: Path,
        artist: str,
        title: str,
        bpm: int,
        key_camelot: str,
        genre: str = "Unknown",
    ) -> Path:
        """Organiza e renomeia arquivo.
        
        Args:
            source_file: Arquivo original
            artist: Nome do artista
            title: Título da música
            bpm: BPM da track
            key_camelot: Código Camelot
            genre: Gênero musical
            
        Returns:
            Path do arquivo organizado
        """
        # Determina diretório de destino
        dest_dir = self._get_destination_directory(genre, bpm, key_camelot)
        dest_dir.mkdir(parents=True, exist_ok=True)

        # Gera novo nome de arquivo
        new_filename = self._generate_filename(artist, title, bpm, key_camelot, source_file.suffix)

        # Path completo de destino
        dest_path = dest_dir / new_filename

        # Se arquivo já existe, adiciona sufixo numérico
        dest_path = self._ensure_unique_path(dest_path)

        # Track duplicada na playlist: arquivo já foi movido por processamento anterior
        if not source_file.exists():
            if dest_path.exists():
                logger.debug("file_already_moved", dest=str(dest_path))
                return dest_path
            # Destino pode ter nome base (sem sufixo " 1") se foi a primeira cópia
            base_dest = dest_dir / new_filename
            if base_dest.exists():
                logger.debug("file_already_moved", dest=str(base_dest))
                return base_dest
            raise FileNotFoundError(2, "No such file or directory", str(source_file))

        # Move/copia arquivo
        try:
            shutil.move(str(source_file), str(dest_path))
            logger.info("file_organized", source=source_file.name, dest=str(dest_path))
        except Exception as e:
            # Se move falhar, tenta copiar
            logger.warning("move_failed_trying_copy", error=str(e))
            shutil.copy2(str(source_file), str(dest_path))
            source_file.unlink()

        return dest_path

    def _get_destination_directory(self, genre: str, bpm: int, key_camelot: str) -> Path:
        """Determina diretório de destino baseado em critério.
        
        Args:
            genre: Gênero musical
            bpm: BPM
            key_camelot: Camelot code
            
        Returns:
            Path do diretório
        """
        if self.organize_by == "genre":
            # Organiza por gênero
            genre_sanitized = sanitize_filename(genre) if genre else "Unknown"
            return self.output_dir / genre_sanitized

        elif self.organize_by == "bpm":
            # Organiza por range de BPM (ex: 120-130)
            bpm_range = (bpm // 10) * 10
            return self.output_dir / f"{bpm_range}-{bpm_range + 9}BPM"

        elif self.organize_by == "key":
            # Organiza por Key Camelot
            if key_camelot and key_camelot != "Unknown":
                return self.output_dir / key_camelot
            return self.output_dir / "Unknown"

        else:  # flat
            # Sem organização, tudo na raiz
            return self.output_dir

    def _generate_filename(
        self, artist: str, title: str, bpm: int, key_camelot: str, extension: str
    ) -> str:
        """Gera nome de arquivo padronizado.
        
        Padrão: [BPM] - [KEY] - Artista - Título.ext
        
        Args:
            artist: Artista
            title: Título
            bpm: BPM
            key_camelot: Camelot code
            extension: Extensão (.mp3, .flac, etc)
            
        Returns:
            Nome de arquivo sanitizado
        """
        # Componentes do nome
        parts = []

        # BPM
        if bpm > 0:
            parts.append(f"[{bpm}]")

        # Key Camelot
        if key_camelot and key_camelot != "Unknown":
            parts.append(f"[{key_camelot}]")

        # Artista e título
        artist_sanitized = sanitize_filename(artist, max_length=50)
        title_sanitized = sanitize_filename(title, max_length=80)

        parts.append(artist_sanitized)
        parts.append(title_sanitized)

        # Junta com separador
        filename = " - ".join(parts)

        # Adiciona extensão
        filename = f"{filename}{extension}"

        return filename

    def _ensure_unique_path(self, path: Path) -> Path:
        """Garante que path é único, adicionando sufixo se necessário.
        
        Args:
            path: Path desejado
            
        Returns:
            Path único
        """
        if not path.exists():
            return path

        # Adiciona sufixo numérico
        stem = path.stem
        suffix = path.suffix
        parent = path.parent
        counter = 1

        while True:
            new_path = parent / f"{stem} ({counter}){suffix}"
            if not new_path.exists():
                return new_path
            counter += 1

            # Limite de segurança
            if counter > 1000:
                raise Exception(f"Não foi possível criar nome único para {path}")

    def create_summary_file(self, dest_dir: Path, tracks_info: list[dict]) -> Path:
        """Cria arquivo de resumo da playlist.
        
        Args:
            dest_dir: Diretório onde criar o arquivo
            tracks_info: Lista de dicionários com info das tracks
            
        Returns:
            Path do arquivo criado
        """
        summary_path = dest_dir / "playlist_info.txt"

        with open(summary_path, "w", encoding="utf-8") as f:
            f.write("=" * 80 + "\n")
            f.write("DJ PLAYLIST AUTOMATOR - RESUMO DA PLAYLIST\n")
            f.write("=" * 80 + "\n\n")

            f.write(f"Total de tracks: {len(tracks_info)}\n")
            f.write(f"Diretório: {dest_dir}\n\n")

            f.write("-" * 80 + "\n")
            f.write("TRACKS:\n")
            f.write("-" * 80 + "\n\n")

            for i, track in enumerate(tracks_info, 1):
                f.write(f"{i:3d}. [{track.get('bpm', '???')}] - [{track.get('camelot', '???')}] - "
                       f"{track.get('artist', 'Unknown')} - {track.get('title', 'Unknown')}\n")
                f.write(f"      Gênero: {track.get('genre', 'Unknown')}\n")
                f.write(f"      Arquivo: {track.get('filename', 'N/A')}\n\n")

            f.write("-" * 80 + "\n")

        logger.info("summary_file_created", path=str(summary_path))
        return summary_path
