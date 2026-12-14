from typing import Optional, Dict, Any
import openpyxl
from ..base import BaseTestCase
from models.test_result import TestResult

class TC01SheetStructure(BaseTestCase):
    test_id = "TC-01"
    title = "Workbook & Sheet Structure"
    category = "Structural"
    severity = "CRITICAL"

    def run(
        self,
        reviewed_ws: openpyxl.worksheet.worksheet.Worksheet,
        source_ws: Optional[openpyxl.worksheet.worksheet.Worksheet] = None,
        reviewed_wb: Optional[openpyxl.workbook.Workbook] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> TestResult:
        sheet_names = reviewed_wb.sheetnames if reviewed_wb else [reviewed_ws.title]
        passed = (len(sheet_names) == 1 and sheet_names[0] == "Sheet1")

        if passed:
            summary = "Workbook contains exactly 1 sheet titled 'Sheet1'."
            remediation = None
        else:
            summary = f"Expected single sheet 'Sheet1', got {sheet_names}."
            remediation = "Ensure only one active sheet named 'Sheet1' is present."

        return TestResult(
            test_id=self.test_id,
            title=self.title,
            category=self.category,
            passed=passed,
            severity=self.severity,
            summary=summary,
            details={"sheet_names": sheet_names},
            remediation=remediation
        )
