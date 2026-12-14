import re
from typing import Dict, Any
from .base import BaseRule
from models.row_entry import RowEntry

class ErrorCategoryRule(BaseRule):
    """
    Action Item 4: Delimiter Standardization for Error Categories.
    Converts comma delimiters to ' # ' using quote-aware parsing to preserve internal commas.
    """
    rule_id = "ACTION_ITEM_4"
    name = "Error Categories Delimiter Standardization (' # ')"

    @staticmethod
    def reformat_categories(cat_str: Any) -> str:
        if cat_str is None:
            return ""
        text = str(cat_str).strip()
        if not text or text in ["nan", "None", "-"]:
            return ""

        # Clean existing stray commas around hash
        text = re.sub(r',\s*#', ' #', text)
        text = re.sub(r'#\s*,', '#', text)

        tokens = [t.strip() for t in re.findall(r'(?:"[^"]*"|[^,])+', text) if t.strip()]
        if len(tokens) <= 1:
            return text
        return " # ".join(tokens)

    def evaluate(self, row: RowEntry) -> Dict[str, Any]:
        raw_val = row.error_categories
        reformatted = self.reformat_categories(raw_val)
        return {
            "status": "reformatted" if reformatted != str(raw_val or "") else "unchanged",
            "reformatted_text": reformatted,
            "original_text": raw_val
        }
