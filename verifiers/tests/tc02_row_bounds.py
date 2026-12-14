from typing import Optional, Dict, Any
import openpyxl
from ..base import BaseTestCase
from models.test_result import TestResult

class TC02RowBounds(BaseTestCase):
    test_id = "TC-02"
    title = "Row Bounds & Ghost Row Pruning"
    category = "Structural"
    severity = "CRITICAL"

    def run(
        self,
        reviewed_ws: openpyxl.worksheet.worksheet.Worksheet,
        source_ws: Optional[openpyxl.worksheet.worksheet.Worksheet] = None,
        reviewed_wb: Optional[openpyxl.workbook.Workbook] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> TestResult:
        max_r = reviewed_ws.max_row
        expected_rows = context.get("expected_rows") if context else None

        if not expected_rows:
            if source_ws is not None:
                valid_count = 0
                for r in range(2, source_ws.max_row + 1):
                    sno = source_ws.cell(row=r, column=1).value
                    core = source_ws.cell(row=r, column=9).value
                    if sno is not None or core is not None:
                        valid_count += 1
                    else:
                        break
                expected_rows = valid_count + 1
            else:
                last_non_empty = max_r
                while last_non_empty > 1:
                    if reviewed_ws.cell(row=last_non_empty, column=1).value is not None or reviewed_ws.cell(row=last_non_empty, column=9).value is not None:
                        break
                    last_non_empty -= 1
                expected_rows = last_non_empty

        passed = (max_r == expected_rows)

        if passed:
            summary = f"Exactly {max_r} rows present (1 header + {max_r - 1} entries). Ghost rows cleanly pruned."
            remediation = None
        else:
            summary = f"Expected {expected_rows} rows, got {max_r} rows."
            remediation = f"Prune trailing blank rows so sheet terminates at row {expected_rows}."

        return TestResult(
            test_id=self.test_id,
            title=self.title,
            category=self.category,
            passed=passed,
            severity=self.severity,
            summary=summary,
            details={"actual_max_row": max_r, "expected_max_row": expected_rows},
            remediation=remediation
        )
