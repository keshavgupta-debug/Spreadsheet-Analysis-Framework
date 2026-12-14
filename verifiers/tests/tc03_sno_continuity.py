from typing import Optional, Dict, Any, List
import openpyxl
from ..base import BaseTestCase
from models.test_result import TestResult

class TC03SNoContinuity(BaseTestCase):
    test_id = "TC-03"
    title = "S.No Continuity & Clean Integer Formatting"
    category = "Structural"
    severity = "CRITICAL"

    def run(
        self,
        reviewed_ws: openpyxl.worksheet.worksheet.Worksheet,
        source_ws: Optional[openpyxl.worksheet.worksheet.Worksheet] = None,
        reviewed_wb: Optional[openpyxl.workbook.Workbook] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> TestResult:
        failing_rows: List[int] = []
        max_r = reviewed_ws.max_row

        if max_r < 2:
            return TestResult(
                test_id=self.test_id,
                title=self.title,
                category=self.category,
                passed=False,
                severity=self.severity,
                summary="Workbook contains no data rows (max_row < 2).",
                remediation="Ensure workbook has header plus at least one data row."
            )

        first_sno = reviewed_ws.cell(row=2, column=1).value
        start_sno = context.get("expected_start_sno") if context and context.get("expected_start_sno") is not None else first_sno

        if not isinstance(start_sno, int) or isinstance(start_sno, bool):
            return TestResult(
                test_id=self.test_id,
                title=self.title,
                category=self.category,
                passed=False,
                severity=self.severity,
                summary=f"Starting S.No in Row 2 is not an integer: {repr(first_sno)}.",
                failing_rows=[2],
                details={"failing_rows_count": 1},
                remediation="Cast all S.No values to integers (int(float(val))) sequentially."
            )

        for r in range(2, max_r + 1):
            sno_val = reviewed_ws.cell(row=r, column=1).value
            expected_sno = start_sno + (r - 2)
            if sno_val != expected_sno or not isinstance(sno_val, int) or isinstance(sno_val, bool):
                failing_rows.append(r)

        passed = len(failing_rows) == 0
        end_sno = start_sno + max_r - 2

        if passed:
            summary = f"All {max_r - 1} S.No values are continuous sequential integers {start_sno} through {end_sno}."
            remediation = None
        else:
            summary = f"Found {len(failing_rows)} rows with non-integer or discontinuous S.No values (expected {start_sno}..{end_sno})."
            remediation = "Cast all S.No values to integers (int(float(val))) sequentially."

        return TestResult(
            test_id=self.test_id,
            title=self.title,
            category=self.category,
            passed=passed,
            severity=self.severity,
            summary=summary,
            failing_rows=failing_rows[:20],
            details={"failing_rows_count": len(failing_rows)},
            remediation=remediation
        )
