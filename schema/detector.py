from typing import List, Optional
import openpyxl
from models.schema_spec import SchemaSpec

class SchemaDetector:
    """Automatically analyzes headers to detect column layout and section bounds."""
    
    @staticmethod
    def detect_from_worksheet(ws: openpyxl.worksheet.worksheet.Worksheet) -> SchemaSpec:
        max_col = ws.max_column
        headers = [ws.cell(row=1, column=c).value for c in range(1, max_col + 1)]
        return SchemaDetector.detect_from_headers(headers)

    @staticmethod
    def detect_from_headers(headers: List[Optional[str]]) -> SchemaSpec:
        total_cols = len(headers)
        
        # Locate en_Client
        en_client_idx = None
        has_revision_done = False
        
        for idx, h in enumerate(headers, 1):
            h_str = str(h or "").strip().lower()
            if "revision done" in h_str:
                has_revision_done = True
            if "en_client" in h_str:
                en_client_idx = idx

        if en_client_idx is None:
            # Default to Col 16 if not found
            en_client_idx = 17 if has_revision_done else 16

        # Determine transliteration columns based on en_client position
        # In standard 24-col: en_client is Col 16. Transliterations are Col 20 & 21.
        # In 25-col (with Revision done): en_client is Col 17. Transliterations are Col 21 & 22.
        if en_client_idx == 17 or has_revision_done:
            base_col_count = 25
            col_t_idx = 21
            col_u_idx = 22
        else:
            base_col_count = 24
            col_t_idx = 20
            col_u_idx = 21

        return SchemaSpec(
            total_columns=total_cols,
            has_revision_done=has_revision_done,
            en_client_col_index=en_client_idx,
            col_t_index=col_t_idx,
            col_u_index=col_u_idx,
            base_column_count=base_col_count,
            headers=[str(h or "") for h in headers]
        )
