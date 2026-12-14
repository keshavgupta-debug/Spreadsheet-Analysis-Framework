from typing import Dict, Any, List
from .base import BaseRule
from models.row_entry import RowEntry
from core.pipe_utils import split_synonyms, count_pipes
from core.string_metrics import is_similar_spelling, is_separator_split, clean_for_search

class NativeSynonymPipeRule(BaseRule):
    """
    Action Item 2: Native Synonyms Pipe Consistency (Cols K, L, M).
    For M synonyms in Col M, Col L must have exactly M - 1 pipes.
    """
    rule_id = "ACTION_ITEM_2"
    name = "Native Synonyms Pipe Consistency (KL Match)"

    @staticmethod
    def get_genuine_dropped_words(k_words: List[str], l_words: List[str], k_val: Any, l_val: Any, m_num: Any) -> List[str]:
        if not k_words:
            return []
        if not l_words:
            return list(k_words)
        if m_num is not None and m_num >= 1 and len(k_words) == len(l_words) == m_num:
            return []
        if is_separator_split(str(k_val or ""), str(l_val or "")):
            return []

        dropped = []
        for kw in k_words:
            matched = False
            for lw in l_words:
                if is_similar_spelling(kw, lw):
                    matched = True
                    break
                ckw = clean_for_search(kw)
                clw = clean_for_search(lw)
                if ckw and clw and (ckw in clw or clw in ckw) and min(len(ckw), len(clw)) >= 4:
                    matched = True
                    break
            if not matched:
                dropped.append(kw)
        return dropped

    def evaluate(self, row: RowEntry) -> Dict[str, Any]:
        k_words = split_synonyms(row.synonyms)
        l_words = split_synonyms(row.corrected_synonyms)
        m_num = row.no_of_synonyms

        exp_p = max(0, m_num - 1) if m_num is not None and m_num >= 1 else -1
        dropped = self.get_genuine_dropped_words(k_words, l_words, row.synonyms, row.corrected_synonyms, m_num)

        errors = []
        is_ok = False

        if m_num is not None:
            if m_num == 0:
                if l_words:
                    errors.append(f"M is 0 but Col L has synonyms (L has {len(l_words)} words)")
                else:
                    is_ok = True
            elif m_num >= 1:
                if len(l_words) != m_num:
                    errors.append(f"L pipe mismatch (exp {exp_p}, L={len(l_words)-1})")
                else:
                    is_ok = True
        elif m_num is None:
            if not k_words and not l_words:
                is_ok = True
            else:
                errors.append("M is blank but K/L filled")

        status = ("okay" if m_num is not None else "okay (No synonyms)") if is_ok else "unmatched"

        return {
            "status": status,
            "is_ok": is_ok,
            "dropped_words": dropped,
            "errors": errors,
            "expected_pipes": exp_p,
            "actual_pipes": len(l_words) - 1 if l_words else -1
        }
