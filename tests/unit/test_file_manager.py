"""Testes para file_manager utilities."""

import pytest
from pathlib import Path
from src.utils.file_manager import sanitize_filename, FileOrganizer


class TestSanitizeFilename:
    """Testes de sanitização de nomes de arquivo."""

    def test_remove_invalid_chars(self):
        """Remove caracteres inválidos."""
        assert sanitize_filename("Artist: Song/Name?") == "Artist Song Name"
        assert sanitize_filename('Track "Name" | Album') == "Track Name  Album"

    def test_remove_multiple_spaces(self):
        """Remove espaços múltiplos."""
        assert sanitize_filename("Artist    -    Song") == "Artist - Song"

    def test_trim_spaces(self):
        """Remove espaços das bordas."""
        assert sanitize_filename("  Artist - Song  ") == "Artist - Song"

    def test_remove_trailing_dots(self):
        """Remove pontos no final."""
        assert sanitize_filename("Track Name...") == "Track Name"

    def test_length_limit(self):
        """Limita tamanho do nome."""
        long_name = "A" * 300
        result = sanitize_filename(long_name, max_length=200)
        assert len(result) == 200

    def test_preserve_extension(self):
        """Preserva extensão ao truncar."""
        long_name = "A" * 300 + ".mp3"
        result = sanitize_filename(long_name, max_length=200)
        assert result.endswith(".mp3")
        assert len(result) <= 200

    def test_empty_string_fallback(self):
        """Usa nome padrão se string ficar vazia."""
        assert sanitize_filename("///:::") == "unnamed"


class TestFileOrganizer:
    """Testes do organizador de arquivos."""

    def test_init(self, tmp_path):
        """Testa inicialização."""
        organizer = FileOrganizer(tmp_path, organize_by="genre")
        assert organizer.output_dir == tmp_path
        assert organizer.organize_by == "genre"
        assert tmp_path.exists()

    def test_generate_filename(self, tmp_path):
        """Testa geração de nome de arquivo."""
        organizer = FileOrganizer(tmp_path)

        filename = organizer._generate_filename(
            artist="Artist Name",
            title="Song Title",
            bpm=128,
            key_camelot="8B",
            extension=".mp3",
        )

        assert "[128]" in filename
        assert "[8B]" in filename
        assert "Artist Name" in filename
        assert "Song Title" in filename
        assert filename.endswith(".mp3")

    def test_destination_directory_genre(self, tmp_path):
        """Testa organização por gênero."""
        organizer = FileOrganizer(tmp_path, organize_by="genre")

        dest = organizer._get_destination_directory("House", 128, "8B")
        assert dest == tmp_path / "House"

    def test_destination_directory_bpm(self, tmp_path):
        """Testa organização por BPM."""
        organizer = FileOrganizer(tmp_path, organize_by="bpm")

        dest = organizer._get_destination_directory("House", 128, "8B")
        assert dest == tmp_path / "120-129BPM"

    def test_destination_directory_flat(self, tmp_path):
        """Testa organização flat."""
        organizer = FileOrganizer(tmp_path, organize_by="flat")

        dest = organizer._get_destination_directory("House", 128, "8B")
        assert dest == tmp_path
