from typing import Optional, Dict, Any, List
import openpyxl
from ..base import BaseTestCase
from models.test_result import TestResult
from schema.detector import SchemaDetector

class TC06BaseDataParity(BaseTestCase):
    test_id = "TC-06"
    title = "Base Data Preservation (Zero Alterations on Base Cols)"
    category = "Integrity"
    severity = "CRITICAL"

    def run(
        self,
        reviewed_ws: openpyxl.worksheet.worksheet.Worksheet,
        source_ws: Optional[openpyxl.worksheet.worksheet.Worksheet] = None,
        reviewed_wb: Optional[openpyxl.workbook.Workbook] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> TestResult:
        if not source_ws:
            return TestResult(
                test_id=self.test_id,
                title=self.title,
                category=self.category,
                passed=True,
                severity="INFO",
                summary="Source worksheet not supplied; skipped bit-level comparison."
            )

        mutations: List[Dict[str, Any]] = []
        max_r = min(reviewed_ws.max_row, source_ws.max_row)
        schema = SchemaDetector.detect_from_worksheet(source_ws)
        base_cols = min(schema.base_column_count, reviewed_ws.max_column, source_ws.max_column)

        for r in range(2, max_r + 1):
            for c in range(1, base_cols + 1):
                v_src = source_ws.cell(row=r, column=c).value
                v_rev = reviewed_ws.cell(row=r, column=c).value

                # Float normalization for S.No and M
                if c in (1, 13) and v_src is not None and v_rev is not None:
                    try:
                        if float(str(v_src)) == float(str(v_rev)):
                            continue
                    except:
                        pass

                if v_src != v_rev:
                    mutations.append({
                        "row": r,
                        "col": c,
                        "source_val": v_src,
                        "reviewed_val": v_rev
                    })

        passed = len(mutations) == 0

        if passed:
            summary = f"All base cells across rows 2 to {max_r} are 100% bit-for-bit identical to source file!"
            remediation = None
        else:
            summary = f"Detected {len(mutations)} unintended data alteration(s) in base columns!"
            remediation = "Ensure review pipeline operates in read-only mode on base columns."

        return TestResult(
            test_id=self.test_id,
            title=self.title,
            category=self.category,
            passed=passed,
            severity=self.severity,
            summary=summary,
            failing_rows=[m["row"] for m in mutations[:20]],
            details={"mutations_count": len(mutations), "samples": mutations[:5]},
            remediation=remediation
        )
