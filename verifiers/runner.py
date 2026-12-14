from typing import List, Dict, Any, Optional
import openpyxl
from models.test_result import TestResult
from .base import BaseTestCase
from .tests import ALL_TEST_CLASSES

class TestRunner:
    """
    Test Runner that executes modular verification test cases.
    Can run all test cases or individual test cases on demand.
    Returns structured TestResult objects ready for CLI display or Dashboard UI rendering.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.test_instances: List[BaseTestCase] = [cls(self.config) for cls in ALL_TEST_CLASSES]

    def list_tests(self) -> List[Dict[str, str]]:
        """Returns metadata for all available test cases (useful for Dashboard UI checklists)."""
        return [
            {
                "test_id": t.test_id,
                "title": t.title,
                "category": t.category,
                "severity": t.severity
            }
            for t in self.test_instances
        ]

    def run_all(
        self,
        reviewed_excel_path: str,
        source_excel_path: Optional[str] = None,
        mirror_excel_path: Optional[str] = None,
        expected_rows: Optional[int] = None,
        expected_columns: Optional[int] = None
    ) -> List[TestResult]:
        wb_rev = openpyxl.load_workbook(reviewed_excel_path, data_only=True)
        ws_rev = wb_rev.active

        ws_src = None
        if source_excel_path:
            wb_src = openpyxl.load_workbook(source_excel_path, data_only=True)
            ws_src = wb_src.active

        context = {
            "reviewed_file_path": reviewed_excel_path,
            "source_file_path": source_excel_path,
            "mirror_file_path": mirror_excel_path,
            "expected_rows": expected_rows,
            "expected_columns": expected_columns
        }

        results: List[TestResult] = []
        for test in self.test_instances:
            res = test.run(
                reviewed_ws=ws_rev,
                source_ws=ws_src,
                reviewed_wb=wb_rev,
                context=context
            )
            results.append(res)

        return results

    def run_single(
        self,
        test_id: str,
        reviewed_excel_path: str,
        source_excel_path: Optional[str] = None
    ) -> Optional[TestResult]:
        """Runs a single test case by ID (e.g. 'TC-07')."""
        target = next((t for t in self.test_instances if t.test_id.lower() == test_id.lower()), None)
        if not target:
            return None

        wb_rev = openpyxl.load_workbook(reviewed_excel_path, data_only=True)
        ws_src = None
        if source_excel_path:
            ws_src = openpyxl.load_workbook(source_excel_path, data_only=True).active

        return target.run(
            reviewed_ws=wb_rev.active,
            source_ws=ws_src,
            reviewed_wb=wb_rev,
            context={"reviewed_file_path": reviewed_excel_path, "source_file_path": source_excel_path}
        )
