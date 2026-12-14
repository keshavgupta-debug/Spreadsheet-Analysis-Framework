import re
from typing import Dict, Any, List
from .base import BaseRule
from models.row_entry import RowEntry
from core.normalizer import normalize_indic, clean_for_search
from core.string_metrics import is_similar_spelling
from core.skeleton import extract_consonant_skeleton

class StrictOptionACommentRule(BaseRule):
    """
    Action Item 2 (Sub-rule): Strict Option A Validation (Col O Comments).
    Every dropped synonym in Col K missing from Col L must be explicitly referenced in native script in Col O.
    """
    rule_id = "STRICT_OPTION_A"
    name = "Strict Option A Dropped Word Comments Validation"

    @staticmethod
    def is_word_in_comments_strict(dropped_word: str, col_o_text: Any) -> bool:
        if not col_o_text:
            return False
        no = clean_for_search(col_o_text)
        nd = clean_for_search(dropped_word)
        if not nd:
            return True
        if nd in no:
            return True

        raw_clauses = re.split(r'[\n\r;:\-–—"\'`()\[\]{}]+', normalize_indic(col_o_text))
        clauses = [c.strip() for c in raw_clauses if c.strip()]
        words = [w.strip() for w in re.split(r'\s+', normalize_indic(col_o_text)) if len(w.strip()) >= 2]
        for c in clauses + words:
            nc = clean_for_search(c)
            if not nc:
                continue
            if is_similar_spelling(nd, nc):
                return True
            if (nd in nc or nc in nd) and min(len(nd), len(nc)) >= 3:
                return True

        sk_nd = extract_consonant_skeleton(nd)
        sk_no = extract_consonant_skeleton(no)
        if sk_nd and len(sk_nd) >= 2 and sk_nd in sk_no:
            return True

        co_lower = str(col_o_text).lower()
        blanket = [
            "all synonyms removed", "removed all synonyms", "none of the synonyms",
            "all are invalid", "none are synonyms", "all removed"
        ]
        if any(b in co_lower for b in blanket):
            return True

        return False

    def evaluate_dropped_words(self, dropped_words: List[str], comments: Any) -> Dict[str, Any]:
        unmentioned = [dw for dw in dropped_words if not self.is_word_in_comments_strict(dw, comments)]
        if not dropped_words:
            status = "okay" if comments else ""
            error = None
        elif not unmentioned:
            status = "okay"
            error = None
        else:
            status = f"Col O missing dropped synonym(s): {', '.join(unmentioned)}"
            error = status

        return {
            "status": status,
            "unmentioned": unmentioned,
            "error": error,
            "is_ok": len(unmentioned) == 0
        }

    def evaluate(self, row: RowEntry) -> Dict[str, Any]:
        return {}
