"""Testes para Camelot Wheel conversion."""

import pytest
from src.audio.camelot import (
    to_camelot,
    from_camelot,
    get_compatible_keys,
    normalize_key_format,
)


class TestCamelotConversion:
    """Testes de conversão Musical Key <-> Camelot."""

    def test_major_key_to_camelot(self):
        """Testa conversão de major keys."""
        assert to_camelot("C Major") == "8B"
        assert to_camelot("G Major") == "9B"
        assert to_camelot("D Major") == "10B"

    def test_minor_key_to_camelot(self):
        """Testa conversão de minor keys."""
        assert to_camelot("A Minor") == "8A"
        assert to_camelot("E Minor") == "9A"
        assert to_camelot("B Minor") == "10A"

    def test_sharp_keys(self):
        """Testa keys com sustenido."""
        assert to_camelot("C# Major") == "3B"
        assert to_camelot("F# Minor") == "11A"

    def test_flat_keys(self):
        """Testa keys com bemol."""
        assert to_camelot("Db Major") == "3B"
        assert to_camelot("Bb Minor") == "3A"

    def test_invalid_key(self):
        """Testa key inválida."""
        assert to_camelot("X Major") == "Unknown"
        assert to_camelot("") == "Unknown"

    def test_from_camelot(self):
        """Testa conversão reversa Camelot -> Key."""
        assert from_camelot("8B") == "C Major"
        assert from_camelot("8A") == "A Minor"

    def test_compatible_keys(self):
        """Testa busca de keys compatíveis."""
        compatible = get_compatible_keys("8B")

        assert "8B" in compatible  # Mesmo código
        assert "8A" in compatible  # Relativa
        assert "7B" in compatible  # -1
        assert "9B" in compatible  # +1

        assert len(compatible) == 4

    def test_normalize_key_format(self):
        """Testa normalização de formato."""
        assert normalize_key_format("Cmaj") == "C Major"
        assert normalize_key_format("am") == "A Minor"
        assert normalize_key_format("f#min") == "F# Minor"


class TestCamelotWheel:
    """Testes da estrutura do Camelot Wheel."""

    def test_all_keys_have_camelot(self):
        """Verifica que todas as keys musicais têm código Camelot."""
        from src.audio.camelot import CAMELOT_WHEEL

        # Deve ter 24 keys (12 major + 12 minor)
        assert len(CAMELOT_WHEEL) >= 24

    def test_camelot_codes_valid(self):
        """Verifica que todos os códigos Camelot são válidos."""
        from src.audio.camelot import CAMELOT_WHEEL

        for camelot in CAMELOT_WHEEL.values():
            # Formato: número (1-12) + letra (A/B)
            assert len(camelot) in [2, 3]  # "8B" ou "10B"
            assert camelot[-1] in ["A", "B"]
            number = int(camelot[:-1])
            assert 1 <= number <= 12
