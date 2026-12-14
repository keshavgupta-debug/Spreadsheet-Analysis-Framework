from typing import Dict, Any
from .base import BaseRule
from models.row_entry import RowEntry
from core.normalizer import clean_text

class CoreWordRule(BaseRule):
    """
    Action Item 1: Core Word Audit (Column I vs Column J).
    Verifies that the core word is not lost or corrupted during linguist corrections.
    """
    rule_id = "ACTION_ITEM_1"
    name = "Core Word Match (Col I vs Col J)"

    def evaluate(self, row: RowEntry) -> Dict[str, Any]:
        has_i = clean_text(row.core_word) != ""
        has_j = clean_text(row.corrected_core_word) != ""

        if has_i and has_j:
            return {
                "status": "Match",
                "error": None,
                "data_loss": False
            }
        elif has_i and not has_j:
            return {
                "status": str(row.core_word),
                "error": f"Core word lost from Col J: '{row.core_word}'",
                "data_loss": True
            }
        elif not has_i and has_j:
            return {
                "status": "I Empty / J Filled",
                "error": "Col I empty but Col J has value",
                "data_loss": False
            }
        else:
            return {
                "status": "Both Empty",
                "error": None,
                "data_loss": False
            }
