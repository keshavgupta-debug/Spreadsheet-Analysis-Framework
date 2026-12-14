from typing import Optional, Dict, Any, List
import openpyxl
from ..base import BaseTestCase
from models.test_result import TestResult

class TC10TransliterationPipes(BaseTestCase):
    test_id = "TC-10"
    title = "Transliterated Synonyms Pipe Consistency (TU Match)"
    category = "Linguistic"
    severity = "CRITICAL"

    def run(
        self,
        reviewed_ws: openpyxl.worksheet.worksheet.Worksheet,
        source_ws: Optional[openpyxl.worksheet.worksheet.Worksheet] = None,
        reviewed_wb: Optional[openpyxl.workbook.Workbook] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> TestResult:
        unmatched: List[int] = []
        max_r = reviewed_ws.max_row
        max_c = reviewed_ws.max_column
        tu_col = next((c for c in range(1, max_c + 1) if reviewed_ws.cell(row=1, column=c).value == "TU Pipe Match"), 28)

        for r in range(2, max_r + 1):
            val_tu = reviewed_ws.cell(row=r, column=tu_col).value
            if not str(val_tu or "").startswith("okay"):
                unmatched.append(r)

        passed = len(unmatched) == 0

        if passed:
            summary = f"100.00% Transliteration pipe consistency across all {max_r - 1} entries."
            remediation = None
        else:
            summary = f"Found {len(unmatched)} row(s) with transliteration pipe or casing mismatches."
            remediation = "Ensure transliterated corrected synonyms match M - 1 pipes and are strictly lowercase."

        return TestResult(
            test_id=self.test_id,
            title=self.title,
            category=self.category,
            passed=passed,
            severity=self.severity,
            summary=summary,
            failing_rows=unmatched,
            details={"unmatched_count": len(unmatched)},
            remediation=remediation
        )
