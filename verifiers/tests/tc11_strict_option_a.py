from typing import Optional, Dict, Any, List
import openpyxl
from ..base import BaseTestCase
from models.test_result import TestResult

class TC11StrictOptionA(BaseTestCase):
    test_id = "TC-11"
    title = "Col O Strict Option A Validation (Dropped Words in Comments)"
    category = "Linguistic"
    severity = "CRITICAL"

    def run(
        self,
        reviewed_ws: openpyxl.worksheet.worksheet.Worksheet,
        source_ws: Optional[openpyxl.worksheet.worksheet.Worksheet] = None,
        reviewed_wb: Optional[openpyxl.workbook.Workbook] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> TestResult:
        unmentioned_rows: List[int] = []
        max_r = reviewed_ws.max_row
        max_c = reviewed_ws.max_column
        col_o_val_col = next((c for c in range(1, max_c + 1) if reviewed_ws.cell(row=1, column=c).value == "Col O Validation"), 30)

        for r in range(2, max_r + 1):
            val_o = reviewed_ws.cell(row=r, column=col_o_val_col).value
            if val_o and str(val_o).startswith("Col O missing dropped synonym"):
                unmentioned_rows.append(r)

        passed = len(unmentioned_rows) == 0

        if passed:
            summary = "100.00% Compliance with Strict Option A: All dropped synonyms are accounted for in Col O comments."
            remediation = None
        else:
            summary = f"Detected {len(unmentioned_rows)} row(s) where dropped synonyms are missing from Col O comments."
            remediation = "Add dropped native synonyms into Column 15 (Comments) with explanation."

        return TestResult(
            test_id=self.test_id,
            title=self.title,
            category=self.category,
            passed=passed,
            severity=self.severity,
            summary=summary,
            failing_rows=unmentioned_rows,
            details={"unmentioned_rows_count": len(unmentioned_rows)},
            remediation=remediation
        )
