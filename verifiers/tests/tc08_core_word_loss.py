from typing import Optional, Dict, Any, List
import openpyxl
from ..base import BaseTestCase
from models.test_result import TestResult

class TC08CoreWordLoss(BaseTestCase):
    test_id = "TC-08"
    title = "Core Word Match (Action Item 1: 0% Data Loss)"
    category = "Linguistic"
    severity = "CRITICAL"

    def run(
        self,
        reviewed_ws: openpyxl.worksheet.worksheet.Worksheet,
        source_ws: Optional[openpyxl.worksheet.worksheet.Worksheet] = None,
        reviewed_wb: Optional[openpyxl.workbook.Workbook] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> TestResult:
        mismatches: List[int] = []
        max_r = reviewed_ws.max_row
        max_c = reviewed_ws.max_column
        match_col = next((c for c in range(1, max_c + 1) if reviewed_ws.cell(row=1, column=c).value == "IJ match"), 26)

        for r in range(2, max_r + 1):
            val_ij = reviewed_ws.cell(row=r, column=match_col).value
            if val_ij != "Match":
                mismatches.append(r)

        passed = len(mismatches) == 0

        if passed:
            summary = f"100.00% Core Word Match across all {max_r - 1} entries. Zero data loss."
            remediation = None
        else:
            summary = f"Detected {len(mismatches)} core word data loss event(s)!"
            remediation = "Ensure Column 10 (Corrected_Core word) retains the core word from Column 9."

        return TestResult(
            test_id=self.test_id,
            title=self.title,
            category=self.category,
            passed=passed,
            severity=self.severity,
            summary=summary,
            failing_rows=mismatches,
            details={"mismatches_count": len(mismatches)},
            remediation=remediation
        )
