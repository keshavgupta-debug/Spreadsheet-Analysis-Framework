from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from models.row_entry import RowEntry

class BaseRule(ABC):
    """Abstract base class for all pluggable audit rules."""
    
    rule_id: str = "BASE"
    name: str = "Base Audit Rule"
    description: str = ""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}

    @abstractmethod
    def evaluate(self, row: RowEntry) -> Dict[str, Any]:
        """Evaluates the row against this rule."""
        pass
