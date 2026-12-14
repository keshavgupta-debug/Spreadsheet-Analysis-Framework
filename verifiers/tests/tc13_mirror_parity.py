import os
import hashlib
from typing import Optional, Dict, Any
import openpyxl
from ..base import BaseTestCase
from models.test_result import TestResult

class TC13MirrorParity(BaseTestCase):
    test_id = "TC-13"
    title = "Bit-Level SHA-256 Mirror Parity"
    category = "Parity"
    severity = "WARNING"

    @staticmethod
    def compute_sha256(path: str) -> str:
        h = hashlib.sha256()
        with open(path, "rb") as f:
            while chunk := f.read(8192):
                h.update(chunk)
        return h.hexdigest()

    def run(
        self,
        reviewed_ws: openpyxl.worksheet.worksheet.Worksheet,
        source_ws: Optional[openpyxl.worksheet.worksheet.Worksheet] = None,
        reviewed_wb: Optional[openpyxl.workbook.Workbook] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> TestResult:
        file1 = context.get("reviewed_file_path") if context else None
        file2 = context.get("mirror_file_path") if context else None

        if not file1 or not file2 or not os.path.exists(file1) or not os.path.exists(file2):
            return TestResult(
                test_id=self.test_id,
                title=self.title,
                category=self.category,
                passed=True,
                severity="INFO",
                summary="Mirror file paths not provided or missing; skipped SHA-256 parity check."
            )

        hash1 = self.compute_sha256(file1)
        hash2 = self.compute_sha256(file2)
        passed = (hash1 == hash2)

        if passed:
            summary = f"Primary and mirror workbooks have IDENTICAL SHA-256 checksum: {hash1[:16]}..."
            remediation = None
        else:
            summary = f"Checksum mismatch between primary ({hash1[:8]}) and mirror ({hash2[:8]})."
            remediation = "Re-copy the primary verified file to the mirror directory."

        return TestResult(
            test_id=self.test_id,
            title=self.title,
            category=self.category,
            passed=passed,
            severity=self.severity,
            summary=summary,
            details={"primary_hash": hash1, "mirror_hash": hash2},
            remediation=remediation
        )
