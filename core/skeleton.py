import re

def extract_consonant_skeleton(text: str) -> str:
    """
    Strips virama, vowel signs, and diacritics from Indic text,
    leaving only base consonant skeletons for radical fuzzy matching.
    Supports Telugu, Kannada, and Tamil Unicode blocks.
    """
    if not text:
        return ""
    # Strip Telugu, Kannada, and Tamil vowel signs, viramas, and diacritics
    # Telugu: \u0c3e-\u0c56, \u0c62-\u0c63
    # Kannada: \u0c82-\u0cd6, \u0ce2-\u0ce3
    # Tamil: \u0b82-\u0bd7, \u0bcd
    pattern = r'[\u0c3e-\u0c56\u0c62\u0c63\u0c82-\u0cd6\u0ce2\u0ce3\u0b82-\u0bd7\u0c4d\u0ccd\u0bcd]'
    return re.sub(pattern, '', str(text))
