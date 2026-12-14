import datetime
from typing import Optional, Dict, Any, List
import openpyxl
from ..base import BaseTestCase
from models.test_result import TestResult

class TC07MappingFormat(BaseTestCase):
    test_id = "TC-07"
    title = "Column 5 Mapping Number Format ('d-m')"
    category = "Formatting"
    severity = "CRITICAL"

    def run(
        self,
        reviewed_ws: openpyxl.worksheet.worksheet.Worksheet,
        source_ws: Optional[openpyxl.worksheet.worksheet.Worksheet] = None,
        reviewed_wb: Optional[openpyxl.workbook.Workbook] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> TestResult:
        corruptions: List[int] = []
        datetime_count = 0
        max_r = reviewed_ws.max_row

        for r in range(2, max_r + 1):
            cell = reviewed_ws.cell(row=r, column=5)
            val = cell.value

            if isinstance(val, (datetime.datetime, datetime.date)):
                datetime_count += 1
                if cell.number_format != 'd-m':
                    corruptions.append(r)
            elif isinstance(val, str) and "00:00:00" in val:
                corruptions.append(r)

        passed = len(corruptions) == 0

        if passed:
            summary = f"Zero timestamp corruptions. All {datetime_count} datetime cells strictly enforce 'd-m' format."
            remediation = None
        else:
            summary = f"Found {len(corruptions)} row(s) with timestamp corruption or non-'d-m' number format."
            remediation = "Apply cell.number_format = 'd-m' to all datetime instances in Column 5."

        return TestResult(
            test_id=self.test_id,
            title=self.title,
            category=self.category,
            passed=passed,
            severity=self.severity,
            summary=summary,
            failing_rows=corruptions,
            details={"datetime_cells_count": datetime_count, "corrupted_cells_count": len(corruptions)},
            remediation=remediation
        )
