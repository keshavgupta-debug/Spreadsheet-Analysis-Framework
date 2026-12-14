from dataclasses import dataclass, field
from typing import Optional, Any, List

@dataclass
class RowEntry:
    """Represents a single row of spreadsheet data."""
    row_index: int                       # 1-based Excel row number (e.g. 2 for first data row)
    sno: Optional[int] = None            # Clean integer S.No
    orig_source: Optional[str] = None    # Malayalam Source
    entry_script: Optional[str] = None   # Entry in Malayalam script
    language: Optional[str] = None       # Language name (e.g. Tamil, Telugu, Kannada)
    mapping: Any = None                  # Column E (e.g. datetime or string "1-6")
    pos: Optional[str] = None            # Part of speech
    native_script: Optional[str] = None  # Native script
    native_after_sep: Optional[str] = None
    core_word: Optional[str] = None      # Col 9 (I)
    corrected_core_word: Optional[str] = None # Col 10 (J)
    synonyms: Optional[str] = None       # Col 11 (K)
    corrected_synonyms: Optional[str] = None # Col 12 (L)
    no_of_synonyms: Optional[int] = None # Col 13 (M)
    error_categories: Optional[str] = None # Col 14 (N)
    comments: Optional[str] = None       # Col 15 (O)
    revision_done: Optional[str] = None  # Col 16 (P in 25-col)
    en_client: Optional[str] = None
    translit_after_sep: Optional[str] = None
    translit_core: Optional[str] = None
    translit_corr_core: Optional[str] = None
    translit_synonyms: Optional[str] = None      # Transliterated original
    translit_corr_synonyms: Optional[str] = None # Transliterated corrected
    en_core_words: Optional[str] = None
    tamil_core_matches_en: Optional[str] = None
    en_synonyms_ref: Optional[str] = None
    raw_cells: List[Any] = field(default_factory=list)
