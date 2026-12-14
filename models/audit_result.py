from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional

@dataclass
class RowAuditEvaluation:
    """Outcome of auditing a single row."""
    row_index: int
    sno: Optional[int]
    ij_match: str                   # 'Match', or lost core word
    kl_match: str                   # 'okay', 'unmatched'
    tu_match: str                   # 'okay', 'unmatched'
    dropped_synonyms: str           # Pipe-separated dropped words
    col_o_validation: str           # 'okay', or missing dropped words message
    review_flag: str                # 'OK', or ' # '-joined error messages
    eliminated_translit: str        # Pipe-separated eliminated transliterations
    is_ok: bool                     # True if review_flag == 'OK'
    errors: List[str] = field(default_factory=list)

@dataclass
class AuditSummary:
    """Aggregated metrics across the entire dataset."""
    language: str
    total_entries: int
    clean_ok_rows: int
    flagged_rows_count: int
    core_word_loss_count: int
    clean_percentage: float
    flagged_details: List[Dict[str, Any]] = field(default_factory=list)
    execution_time_seconds: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "language": self.language,
            "total_entries": self.total_entries,
            "clean_ok_rows": self.clean_ok_rows,
            "flagged_rows_count": self.flagged_rows_count,
            "core_word_loss_count": self.core_word_loss_count,
            "clean_percentage": f"{self.clean_percentage:.2f}%",
            "execution_time_seconds": round(self.execution_time_seconds, 2),
            "flagged_details": self.flagged_details
        }
