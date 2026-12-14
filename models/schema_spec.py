from dataclasses import dataclass, field
from typing import List, Dict, Optional

@dataclass
class SchemaSpec:
    """Defines the column layout and section bounds of an IDAF spreadsheet."""
    total_columns: int
    has_revision_done: bool           # True if 25-col schema with 'Revision done'
    en_client_col_index: int          # 1-based index of en_Client column
    col_t_index: int                  # Transliterated original synonyms (Col 20 in 24-col, Col 21 in 25-col)
    col_u_index: int                  # Transliterated corrected synonyms (Col 21 in 24-col, Col 22 in 25-col)
    base_column_count: int            # 24 or 25
    headers: List[str] = field(default_factory=list)
