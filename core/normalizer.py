import unicodedata
import re
from typing import Any, Optional

def normalize_indic(text: Any) -> str:
    """Normalize Unicode to NFC and standardize Indic diacritics."""
    if text is None:
        return ""
    s = unicodedata.normalize('NFC', str(text).strip())
    # Telugu archaic / composite diacritics
    s = s.replace('\u0c46\u0c56', '\u0c48') # ai
    s = s.replace('\u0c46\u0c47\u0c3e', '\u0c4b') # oo
    s = s.replace('\u0c47\u0c3e', '\u0c4b') # ee + aa -> oo
    s = s.replace('\u0c46\u0c3e', '\u0c4a') # e + aa -> o
    s = s.replace('\u0c46\u0c55', '\u0c47') # e + length -> ee
    # Kannada composite diacritics
    s = s.replace('\u0cc6\u0cc2', '\u0cc7') # e + length -> ee
    s = s.replace('\u0cc6\u0cd5', '\u0cca') # e + length -> o
    s = s.replace('\u0cc6\u0cd6', '\u0ccb') # e + ai length -> oo
    s = s.replace('\u0cc7\u0cbe', '\u0ccb') # ee + aa -> oo
    s = s.replace('\u0cc6\u0cbe', '\u0cca') # e + aa -> o
    s = s.replace('\u0cc6\u0cc7', '\u0cc8') # e + ee -> ai
    s = s.replace('\u0cbf\u0cd5', '\u0cc0') # i + length -> ii
    # Tamil orthographic variants from Malayalam transliteration
    s = s.replace('\u0c46\u0c56', '\u0c48')
    return s

def normalize_for_comparison(text: Any) -> str:
    """Standardize transliteration and spelling variants for robust comparison."""
    s = normalize_indic(text)
    # Tamil Grantha & Malayalam orthographic variants
    s = s.replace('ஸ', 'ச').replace('ஶ', 'ச').replace('ஷ', 'ச')
    s = s.replace('ந்', 'ன்')
    s = re.sub(r'ந(?![தத்])', 'ன', s)
    # Kannada Malayalam transliteration variants
    s = s.replace('ಶಯ', 'ಸಯ').replace('ಣ್ಟ', 'ಂಟ')
    return s

def clean_text(text: Any) -> str:
    """Basic whitespace strip and normalization."""
    if text is None:
        return ""
    s = normalize_indic(text)
    if s in ["", "-", "nan", "None"]:
        return ""
    return s

def clean_for_search(text: Any) -> str:
    """Aggressive cleaning: removes punctuation, spaces, quotes, and brackets."""
    if text is None:
        return ""
    s = normalize_for_comparison(text)
    return re.sub(r'[\s"\'`.,;:|()\[\]{}_\\/!?।॥\-–—+=<>*&#@$%^]+', '', s.lower())
