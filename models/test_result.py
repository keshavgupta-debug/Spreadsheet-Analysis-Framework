from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any

@dataclass
class TestResult:
    """Standardized result returned by every verification module."""
    test_id: str                      # e.g., 'TC-01', 'TC-07'
    title: str                        # Human-readable title
    category: str                     # 'Structural', 'Formatting', 'Linguistic', 'Parity'
    passed: bool                      # True if test succeeded with zero flaws
    severity: str = "CRITICAL"        # 'CRITICAL', 'WARNING', 'INFO'
    summary: str = ""                 # High-level one-line outcome
    details: Dict[str, Any] = field(default_factory=dict)
    failing_rows: List[int] = field(default_factory=list) # Row numbers or S.Nos
    remediation: Optional[str] = None # Guidance on how to fix failures

    def to_dict(self) -> Dict[str, Any]:
        return {
            "test_id": self.test_id,
            "title": self.title,
            "category": self.category,
            "passed": self.passed,
            "severity": self.severity,
            "summary": self.summary,
            "failing_rows_count": len(self.failing_rows),
            "failing_rows": self.failing_rows,
            "remediation": self.remediation,
            "details": self.details
        }
