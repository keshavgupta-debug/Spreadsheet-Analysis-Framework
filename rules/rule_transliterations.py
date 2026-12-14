from typing import Dict, Any, List
from .base import BaseRule
from models.row_entry import RowEntry
from core.pipe_utils import split_synonyms, count_pipes
from core.normalizer import clean_for_search

class TransliterationRule(BaseRule):
    """
    Action Item 3: Transliterated Synonyms Pipe Consistency & Casing.
    - Matches expected M - 1 pipes.
    - Generates eliminated transliterations (T present in orig, absent in corr).
    - Enforces lowercasing.
    """
    rule_id = "ACTION_ITEM_3"
    name = "Transliterated Synonyms Pipe & Casing Consistency"

    @staticmethod
    def get_eliminated(orig_val: Any, corr_val: Any) -> str:
        orig_words = split_synonyms(orig_val)
        if not orig_words:
            return ""
        corr_words_set = set(clean_for_search(w) for w in split_synonyms(corr_val))
        elim = [w for w in orig_words if clean_for_search(w) not in corr_words_set]
        return " | ".join(elim)

    def evaluate(self, row: RowEntry) -> Dict[str, Any]:
        t_raw = row.translit_synonyms
        u_raw = row.translit_corr_synonyms
        m_num = row.no_of_synonyms

        # Normalized lowercased versions for comparison
        t_clean = str(t_raw).strip().lower() if t_raw and str(t_raw).strip() not in ('', 'None', 'nan', '-') else None
        u_clean = str(u_raw).strip().lower() if u_raw and str(u_raw).strip() not in ('', 'None', 'nan', '-') else None

        t_words = split_synonyms(t_clean)
        u_words = split_synonyms(u_clean)
        t_p = count_pipes(t_clean)
        u_p = count_pipes(u_clean)
        exp_p = max(0, m_num - 1) if m_num is not None and m_num >= 1 else -1

        elim_t = self.get_eliminated(t_clean, u_clean)
        errors = []
        is_ok = False

        if m_num is not None:
            if m_num == 0:
                if not u_words:
                    is_ok = True
                else:
                    errors.append("M is 0 but Col U has transliterations")
            elif u_p == exp_p:
                is_ok = True
            elif t_p == u_p and u_p == exp_p:
                is_ok = True
            elif u_p > t_p and t_p >= 0 and u_p == exp_p:
                is_ok = True
            else:
                errors.append(f"TU pipe mismatch (exp {exp_p}, T={t_p}, U={u_p})")
        elif m_num is None:
            if not t_words and not u_words:
                is_ok = True
            else:
                errors.append("M is blank but T/U filled")

        status = ("okay" if m_num is not None else "okay (No synonyms)") if is_ok else "unmatched"

        return {
            "status": status,
            "is_ok": is_ok,
            "eliminated": elim_t,
            "errors": errors,
            "lowercased_t": t_clean,
            "lowercased_u": u_clean
        }
