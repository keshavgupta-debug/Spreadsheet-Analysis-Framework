from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import openpyxl
from models.test_result import TestResult

class BaseTestCase(ABC):
    """
    Abstract Base Class for all Verification Test Cases.
    Every test case is an isolated, testable unit that returns a standardized TestResult.
    """
    test_id: str = "TC-00"
    title: str = "Base Test Case"
    category: str = "General"
    severity: str = "CRITICAL" # 'CRITICAL', 'WARNING', 'INFO'

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}

    @abstractmethod
    def run(
        self,
        reviewed_ws: openpyxl.worksheet.worksheet.Worksheet,
        source_ws: Optional[openpyxl.worksheet.worksheet.Worksheet] = None,
        reviewed_wb: Optional[openpyxl.workbook.Workbook] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> TestResult:
        """Executes the test gate and returns a structured TestResult."""
        pass
