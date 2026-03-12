"""Sistema de tagging de metadados ID3 e FLAC."""

from pathlib import Path
from typing import Optional
import requests
import structlog

from mutagen.mp3 import MP3
from mutagen.flac import FLAC, Picture
from mutagen.id3 import ID3, TIT2, TPE1, TALB, TPE2, TDRC, TCON, TBPM, TKEY, COMM, APIC, TSRC
from mutagen.id3 import ID3NoHeaderError

from metadata.models import TagData
from utils.exceptions import TaggingError

logger = structlog.get_logger()


class MetadataTagger:
    """Tagger universal para MP3 (ID3v2.4) e FLAC (Vorbis Comments)."""

    def __init__(self):
        """Inicializa tagger."""
        logger.info("metadata_tagger_initialized")

    def tag_file(self, file_path: Path, tag_data: TagData) -> None:
        """Escreve tags em arquivo de áudio.
        
        Args:
            file_path: Caminho do arquivo
            tag_data: Dados das tags
            
        Raises:
            TaggingError: Se falha ao escrever tags
        """
        if not file_path.exists():
            raise TaggingError(f"Arquivo não encontrado: {file_path}")

        # Download artwork se necessário
        if tag_data.artwork_url and not tag_data.artwork_data:
            tag_data.artwork_data = self._download_artwork(tag_data.artwork_url)

        # Determina formato e tagger apropriado
        suffix = file_path.suffix.lower()

        try:
            if suffix == ".mp3":
                self._tag_mp3(file_path, tag_data)
            elif suffix == ".flac":
                self._tag_flac(file_path, tag_data)
            else:
                raise TaggingError(f"Formato não suportado: {suffix}")

            logger.info("file_tagged", file=file_path.name, format=suffix)

        except Exception as e:
            logger.error("tagging_failed", file=file_path.name, error=str(e))
            raise TaggingError(f"Falha ao escrever tags: {e}")

    def _tag_mp3(self, file_path: Path, tag_data: TagData) -> None:
        """Escreve tags ID3v2.4 em arquivo MP3.
        
        Args:
            file_path: Caminho do MP3
            tag_data: Dados das tags
        """
        try:
            # Carrega ou cria tags ID3
            try:
                audio = MP3(file_path, ID3=ID3)
                if audio.tags is None:
                    audio.add_tags()
            except ID3NoHeaderError:
                audio = MP3(file_path)
                audio.add_tags()

            tags = audio.tags

            # Tags básicas
            tags.add(TIT2(encoding=3, text=tag_data.title))
            tags.add(TPE1(encoding=3, text=tag_data.artist))
            tags.add(TALB(encoding=3, text=tag_data.album))

            if tag_data.album_artist:
                tags.add(TPE2(encoding=3, text=tag_data.album_artist))

            if tag_data.year:
                tags.add(TDRC(encoding=3, text=tag_data.year))

            if tag_data.genre:
                tags.add(TCON(encoding=3, text=tag_data.genre))

            # BPM
            if tag_data.bpm > 0:
                tags.add(TBPM(encoding=3, text=str(tag_data.bpm)))

            # Key
            if tag_data.key:
                # TKEY para key musical
                tags.add(TKEY(encoding=3, text=tag_data.key))

            # Camelot em comentário personalizado
            if tag_data.camelot:
                comment_text = f"Camelot: {tag_data.camelot}"
                if tag_data.comment:
                    comment_text = f"{tag_data.comment} | {comment_text}"
                tags.add(COMM(encoding=3, lang="eng", desc="", text=comment_text))

            # ISRC
            if tag_data.isrc:
                tags.add(TSRC(encoding=3, text=tag_data.isrc))

            # Artwork
            if tag_data.artwork_data:
                tags.add(
                    APIC(
                        encoding=3,
                        mime="image/jpeg",
                        type=3,  # Cover (front)
                        desc="Cover",
                        data=tag_data.artwork_data,
                    )
                )

            # Salva tags
            audio.save(v2_version=4)

        except Exception as e:
            raise TaggingError(f"Erro ao escrever tags ID3: {e}")

    def _tag_flac(self, file_path: Path, tag_data: TagData) -> None:
        """Escreve tags Vorbis Comments em arquivo FLAC.
        
        Args:
            file_path: Caminho do FLAC
            tag_data: Dados das tags
        """
        try:
            audio = FLAC(file_path)

            # Tags básicas
            audio["TITLE"] = tag_data.title
            audio["ARTIST"] = tag_data.artist
            audio["ALBUM"] = tag_data.album

            if tag_data.album_artist:
                audio["ALBUMARTIST"] = tag_data.album_artist

            if tag_data.year:
                audio["DATE"] = tag_data.year

            if tag_data.genre:
                audio["GENRE"] = tag_data.genre

            # BPM
            if tag_data.bpm > 0:
                audio["BPM"] = str(tag_data.bpm)

            # Key
            if tag_data.key:
                audio["KEY"] = tag_data.key

            # Camelot
            if tag_data.camelot:
                audio["CAMELOT"] = tag_data.camelot

            # Comentário
            if tag_data.comment or tag_data.camelot:
                comment = f"{tag_data.comment} | Camelot: {tag_data.camelot}"
                audio["COMMENT"] = comment

            # ISRC
            if tag_data.isrc:
                audio["ISRC"] = tag_data.isrc

            # Track number
            if tag_data.track_number:
                audio["TRACKNUMBER"] = str(tag_data.track_number)

            if tag_data.disc_number:
                audio["DISCNUMBER"] = str(tag_data.disc_number)

            # Artwork
            if tag_data.artwork_data:
                picture = Picture()
                picture.type = 3  # Cover (front)
                picture.mime = "image/jpeg"
                picture.desc = "Cover"
                picture.data = tag_data.artwork_data

                audio.clear_pictures()
                audio.add_picture(picture)

            # Salva
            audio.save()

        except Exception as e:
            raise TaggingError(f"Erro ao escrever tags FLAC: {e}")

    def _download_artwork(self, url: str) -> Optional[bytes]:
        """Baixa imagem de capa.
        
        Args:
            url: URL da imagem
            
        Returns:
            Dados binários da imagem ou None se falhar
        """
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()

            # Valida que é imagem
            content_type = response.headers.get("content-type", "")
            if "image" not in content_type.lower():
                logger.warning("artwork_not_image", content_type=content_type)
                return None

            logger.info("artwork_downloaded", size=len(response.content))
            return response.content

        except Exception as e:
            logger.warning("artwork_download_failed", url=url, error=str(e))
            return None

    def read_tags(self, file_path: Path) -> dict:
        """Lê tags existentes de um arquivo.
        
        Args:
            file_path: Caminho do arquivo
            
        Returns:
            Dicionário com tags
        """
        suffix = file_path.suffix.lower()

        try:
            if suffix == ".mp3":
                return self._read_mp3_tags(file_path)
            elif suffix == ".flac":
                return self._read_flac_tags(file_path)
            else:
                return {}

        except Exception as e:
            logger.error("tag_reading_failed", file=file_path.name, error=str(e))
            return {}

    def _read_mp3_tags(self, file_path: Path) -> dict:
        """Lê tags ID3 de MP3."""
        try:
            audio = MP3(file_path, ID3=ID3)
            if audio.tags is None:
                return {}

            tags = audio.tags

            return {
                "title": str(tags.get("TIT2", "")),
                "artist": str(tags.get("TPE1", "")),
                "album": str(tags.get("TALB", "")),
                "year": str(tags.get("TDRC", "")),
                "genre": str(tags.get("TCON", "")),
                "bpm": str(tags.get("TBPM", "")),
                "key": str(tags.get("TKEY", "")),
            }

        except Exception:
            return {}

    def _read_flac_tags(self, file_path: Path) -> dict:
        """Lê tags Vorbis Comments de FLAC."""
        try:
            audio = FLAC(file_path)

            return {
                "title": audio.get("TITLE", [""])[0],
                "artist": audio.get("ARTIST", [""])[0],
                "album": audio.get("ALBUM", [""])[0],
                "year": audio.get("DATE", [""])[0],
                "genre": audio.get("GENRE", [""])[0],
                "bpm": audio.get("BPM", [""])[0],
                "key": audio.get("KEY", [""])[0],
                "camelot": audio.get("CAMELOT", [""])[0],
            }

        except Exception:
            return {}
