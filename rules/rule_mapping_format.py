import datetime
from typing import Dict, Any
from .base import BaseRule
from models.row_entry import RowEntry

class MappingFormatRule(BaseRule):
    """
    Action Item 5: Column 5 (Mapping) Number Format.
    Ensures that mapping codes (e.g. 1-6, 2-8) are never converted into Excel timestamp strings.
    """
    rule_id = "ACTION_ITEM_5"
    name = "Column 5 Mapping Number Format ('d-m')"

    def evaluate(self, row: RowEntry) -> Dict[str, Any]:
        val = row.mapping
        is_corrupted = False
        is_datetime = isinstance(val, (datetime.datetime, datetime.date))

        if isinstance(val, str) and "00:00:00" in val:
            is_corrupted = True

        return {
            "is_datetime": is_datetime,
            "is_corrupted": is_corrupted,
            "target_format": "d-m",
            "val": val
        }
