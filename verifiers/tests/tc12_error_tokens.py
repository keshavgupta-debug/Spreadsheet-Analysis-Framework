import re
from typing import Optional, Dict, Any, List
import openpyxl
from ..base import BaseTestCase
from models.test_result import TestResult

class TC12ErrorTokens(BaseTestCase):
    test_id = "TC-12"
    title = "Formula & Error Token Sweep (#REF!, #VALUE!, NaN)"
    category = "Integrity"
    severity = "CRITICAL"

    ERROR_TOKENS = ["#REF!", "#VALUE!", "#NAME?", "#N/A", "#DIV/0!", "#NUM!", "NaN"]

    def run(
        self,
        reviewed_ws: openpyxl.worksheet.worksheet.Worksheet,
        source_ws: Optional[openpyxl.worksheet.worksheet.Worksheet] = None,
        reviewed_wb: Optional[openpyxl.workbook.Workbook] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> TestResult:
        found_tokens: List[Dict[str, Any]] = []
        max_r = reviewed_ws.max_row
        max_c = reviewed_ws.max_column

        for r in range(1, max_r + 1):
            for c in range(1, max_c + 1):
                val = reviewed_ws.cell(row=r, column=c).value
                if val is not None and isinstance(val, str):
                    for token in self.ERROR_TOKENS:
                        if token == "NaN":
                            matched = bool(re.search(r"\bNaN\b", val))
                        else:
                            matched = token in val
                        if matched:
                            found_tokens.append({
                                "row": r,
                                "col": c,
                                "token": token,
                                "val": val
                            })

        passed = len(found_tokens) == 0

        if passed:
            summary = f"Zero Excel formulas or error tokens (#REF!, #VALUE!, etc.) found across entire {max_r * max_c:,} cell matrix!"
            remediation = None
        else:
            summary = f"Detected {len(found_tokens)} error token(s) in workbook!"
            remediation = "Inspect and repair invalid formulas or NaN values."

        return TestResult(
            test_id=self.test_id,
            title=self.title,
            category=self.category,
            passed=passed,
            severity=self.severity,
            summary=summary,
            failing_rows=[t["row"] for t in found_tokens[:20]],
            details={"error_tokens_count": len(found_tokens), "samples": found_tokens[:5]},
            remediation=remediation
        )
