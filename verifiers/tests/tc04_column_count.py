from typing import Optional, Dict, Any
import openpyxl
from ..base import BaseTestCase
from models.test_result import TestResult

class TC04ColumnCount(BaseTestCase):
    test_id = "TC-04"
    title = "Column Count Verification"
    category = "Structural"
    severity = "CRITICAL"

    def run(
        self,
        reviewed_ws: openpyxl.worksheet.worksheet.Worksheet,
        source_ws: Optional[openpyxl.worksheet.worksheet.Worksheet] = None,
        reviewed_wb: Optional[openpyxl.workbook.Workbook] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> TestResult:
        actual_cols = reviewed_ws.max_column
        expected_cols = context.get("expected_columns") if context else None
        if not expected_cols:
            row1_vals = [str(reviewed_ws.cell(row=1, column=c).value or "").lower() for c in range(1, actual_cols + 1)]
            has_rev = any("revision done" in v for v in row1_vals)
            expected_cols = 32 if has_rev else 31

        passed = (actual_cols == expected_cols)

        if passed:
            summary = f"Exactly {actual_cols} columns present, matching target schema."
            remediation = None
        else:
            summary = f"Expected {expected_cols} columns, got {actual_cols}."
            remediation = f"Verify export schema and ensure column count equals {expected_cols}."

        return TestResult(
            test_id=self.test_id,
            title=self.title,
            category=self.category,
            passed=passed,
            severity=self.severity,
            summary=summary,
            details={"actual_columns": actual_cols, "expected_columns": expected_cols},
            remediation=remediation
        )
