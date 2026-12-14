import re
from typing import List, Any
from .normalizer import normalize_indic

def split_synonyms(text: Any) -> List[str]:
    """Split pipe/danda-separated synonyms into individual words."""
    if text is None:
        return []
    s = normalize_indic(text)
    if s in ["", "-", "nan", "None"]:
        return []
    return [p.strip() for p in re.split(r'[|।॥]+', s) if p.strip() and p.strip() not in ["", "-", "nan", "None"]]

def count_pipes(text: Any) -> int:
    """Count number of pipe characters in string. Returns -1 if empty."""
    if text is None:
        return -1
    s = str(text).strip()
    if s in ["", "-", "nan", "None"]:
        return -1
    return s.count('|') + s.count('।') + s.count('॥')
