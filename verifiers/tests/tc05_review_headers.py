from typing import Optional, Dict, Any, List, Tuple
import openpyxl
from ..base import BaseTestCase
from models.test_result import TestResult

class TC05ReviewHeaders(BaseTestCase):
    test_id = "TC-05"
    title = "Review Headers Layout & Ordering"
    category = "Structural"
    severity = "CRITICAL"

    REVIEW_HEADERS: List[str] = [
        "IJ match",
        "KL Pipe Match",
        "TU Pipe Match",
        "Dropped Synonyms (in K not L)",
        "Col O Validation",
        "Review Flags (Multiple Error Separator #)",
        "Eliminated Transliterations"
    ]

    def run(
        self,
        reviewed_ws: openpyxl.worksheet.worksheet.Worksheet,
        source_ws: Optional[openpyxl.worksheet.worksheet.Worksheet] = None,
        reviewed_wb: Optional[openpyxl.workbook.Workbook] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> TestResult:
        mismatches: List[str] = []
        max_col = reviewed_ws.max_column

        if max_col < 7:
            return TestResult(
                test_id=self.test_id,
                title=self.title,
                category=self.category,
                passed=False,
                severity=self.severity,
                summary=f"Insufficient columns ({max_col}) to contain all 7 review headers.",
                remediation="Ensure the QA workbook export includes all review columns."
            )

        start_col = max_col - 6
        for offset, expected_h in enumerate(self.REVIEW_HEADERS):
            col_idx = start_col + offset
            actual_h = reviewed_ws.cell(row=1, column=col_idx).value
            if actual_h != expected_h:
                mismatches.append(f"Col {col_idx}: expected '{expected_h}', got '{actual_h}'")

        passed = len(mismatches) == 0

        if passed:
            summary = f"All 7 QA review column headers (Cols {start_col}-{max_col}) are positioned and named with 100% precision."
            remediation = None
        else:
            summary = f"Detected {len(mismatches)} review header mismatch(es)."
            remediation = "Verify header ordering in QAWorkbookWriter."

        return TestResult(
            test_id=self.test_id,
            title=self.title,
            category=self.category,
            passed=passed,
            severity=self.severity,
            summary=summary,
            details={"mismatches": mismatches},
            remediation=remediation
        )
