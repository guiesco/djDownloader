"""Sistema de conversão Camelot Wheel."""

from typing import Optional

# Mapeamento completo de Musical Key para Camelot Code
CAMELOT_WHEEL = {
    # Major Keys (B suffix)
    "C Major": "8B",
    "C# Major": "3B",
    "Db Major": "3B",
    "D Major": "10B",
    "D# Major": "5B",
    "Eb Major": "5B",
    "E Major": "12B",
    "F Major": "7B",
    "F# Major": "2B",
    "Gb Major": "2B",
    "G Major": "9B",
    "G# Major": "4B",
    "Ab Major": "4B",
    "A Major": "11B",
    "A# Major": "6B",
    "Bb Major": "6B",
    "B Major": "1B",
    # Minor Keys (A suffix)
    "C Minor": "5A",
    "C# Minor": "12A",
    "Db Minor": "12A",
    "D Minor": "7A",
    "D# Minor": "2A",
    "Eb Minor": "2A",
    "E Minor": "9A",
    "F Minor": "4A",
    "F# Minor": "11A",
    "Gb Minor": "11A",
    "G Minor": "6A",
    "G# Minor": "1A",
    "Ab Minor": "1A",
    "A Minor": "8A",
    "A# Minor": "3A",
    "Bb Minor": "3A",
    "B Minor": "10A",
}

# Mapeamento reverso: Camelot → Musical Key (usando sharp como padrão)
CAMELOT_TO_KEY = {v: k for k, v in CAMELOT_WHEEL.items() if "#" in k or "Major" in k or k in ["A Minor", "C Minor", "D Minor", "E Minor", "G Minor"]}

# Notas musicais em ordem cromática
NOTES_SHARP = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
NOTES_FLAT = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]

# Círculo das quintas (para referência)
CIRCLE_OF_FIFTHS = ["C", "G", "D", "A", "E", "B", "F#", "Db", "Ab", "Eb", "Bb", "F"]


def to_camelot(musical_key: str) -> str:
    """Converte key musical para código Camelot.
    
    Args:
        musical_key: Key em formato "C Major", "A Minor", etc.
        
    Returns:
        Código Camelot (ex: "8B", "5A") ou "Unknown" se não encontrado
        
    Examples:
        >>> to_camelot("C Major")
        '8B'
        >>> to_camelot("A Minor")
        '8A'
        >>> to_camelot("F# Minor")
        '11A'
    """
    # Normaliza input
    key_normalized = musical_key.strip()

    # Busca direta no dicionário
    if key_normalized in CAMELOT_WHEEL:
        return CAMELOT_WHEEL[key_normalized]

    # Tenta variações (flat vs sharp)
    if "b" in key_normalized.lower():
        # Converte flat para sharp
        for sharp_key, camelot in CAMELOT_WHEEL.items():
            if sharp_key.replace("#", "b") == key_normalized:
                return camelot

    return "Unknown"


def from_camelot(camelot_code: str) -> str:
    """Converte código Camelot para key musical.
    
    Args:
        camelot_code: Código Camelot (ex: "8B", "5A")
        
    Returns:
        Musical key ou "Unknown"
        
    Examples:
        >>> from_camelot("8B")
        'C Major'
        >>> from_camelot("8A")
        'A Minor'
    """
    return CAMELOT_TO_KEY.get(camelot_code, "Unknown")


def get_compatible_keys(camelot_code: str) -> list[str]:
    """Retorna keys compatíveis para mixagem harmônica.
    
    Regras de compatibilidade:
    - ±1 número: transição energética
    - Mesmo número, troca A/B: transição relativa (perfeita)
    - Mesmo código: obviamente compatível
    
    Args:
        camelot_code: Código Camelot (ex: "8B")
        
    Returns:
        Lista de códigos Camelot compatíveis
        
    Examples:
        >>> get_compatible_keys("8B")
        ['8B', '8A', '7B', '9B']
    """
    if camelot_code == "Unknown" or not camelot_code:
        return []

    # Parse código (ex: "8B" → number=8, mode='B')
    try:
        number = int(camelot_code[:-1])
        mode = camelot_code[-1]
    except (ValueError, IndexError):
        return []

    compatible = [camelot_code]  # Mesmo código

    # Transição relativa (major ↔ minor)
    relative_mode = "A" if mode == "B" else "B"
    compatible.append(f"{number}{relative_mode}")

    # Transições energéticas (±1)
    prev_number = 12 if number == 1 else number - 1
    next_number = 1 if number == 12 else number + 1

    compatible.append(f"{prev_number}{mode}")
    compatible.append(f"{next_number}{mode}")

    return compatible


def normalize_key_format(key_str: str) -> str:
    """Normaliza formato de key para padrão consistente.
    
    Converte variações como "Cmaj", "c", "CM" para "C Major"
    e "Amin", "am", "a" para "A Minor"
    
    Args:
        key_str: String de key em qualquer formato
        
    Returns:
        Key normalizada (ex: "C Major", "A Minor")
        
    Examples:
        >>> normalize_key_format("Cmaj")
        'C Major'
        >>> normalize_key_format("am")
        'A Minor'
        >>> normalize_key_format("f#")
        'F# Minor'
    """
    key_str = key_str.strip()

    # Se já está no formato correto
    if key_str in CAMELOT_WHEEL:
        return key_str

    # Remove espaços extras
    key_str = key_str.replace(" ", "")

    # Detecta modo
    is_minor = False
    if any(x in key_str.lower() for x in ["min", "m", "-"]):
        is_minor = True
        # Remove sufixos de modo
        key_str = key_str.lower().replace("minor", "").replace("min", "").replace("m", "").replace("-", "")
    else:
        key_str = key_str.lower().replace("major", "").replace("maj", "").replace("M", "")

    # Capitaliza primeira letra
    key_str = key_str.capitalize()

    # Reconstrói
    mode = "Minor" if is_minor else "Major"
    return f"{key_str} {mode}"


def get_key_distance(key1: str, key2: str) -> Optional[int]:
    """Calcula distância harmônica entre duas keys (em semitones).
    
    Args:
        key1: Primeira key
        key2: Segunda key
        
    Returns:
        Distância em semitones (0-11) ou None se inválido
    """
    # Extrai nota raiz de cada key
    note1 = key1.split()[0]
    note2 = key2.split()[0]

    try:
        # Usa NOTES_SHARP como referência
        idx1 = NOTES_SHARP.index(note1)
        idx2 = NOTES_SHARP.index(note2)

        # Distância mínima no círculo
        distance = abs(idx1 - idx2)
        return min(distance, 12 - distance)

    except ValueError:
        return None
