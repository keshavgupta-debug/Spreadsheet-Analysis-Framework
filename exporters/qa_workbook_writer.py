import os
import datetime
from typing import List, Dict, Any, Optional
import openpyxl
from models.row_entry import RowEntry
from models.audit_result import RowAuditEvaluation
from models.schema_spec import SchemaSpec

class QAWorkbookWriter:
    """Generates the official QA Reviewed spreadsheet containing base columns + 7 audit review columns."""

    REVIEW_HEADERS = [
        "IJ match",
        "KL Pipe Match",
        "TU Pipe Match",
        "Dropped Synonyms (in K not L)",
        "Col O Validation",
        "Review Flags (Multiple Error Separator #)",
        "Eliminated Transliterations"
    ]

    @staticmethod
    def write(
        output_path: str,
        rows: List[RowEntry],
        evaluations: List[RowAuditEvaluation],
        schema: SchemaSpec,
        source_ws: openpyxl.worksheet.worksheet.Worksheet
    ) -> str:
        wb_out = openpyxl.Workbook()
        ws_out = wb_out.active
        ws_out.title = "Sheet1"

        # Headers: Base headers + Review headers
        base_headers = [source_ws.cell(row=1, column=c).value for c in range(1, schema.base_column_count + 1)]
        all_headers = base_headers + QAWorkbookWriter.REVIEW_HEADERS
        ws_out.append(all_headers)

        for idx, (row, ev) in enumerate(zip(rows, evaluations)):
            r_src = row.row_index
            # Exact base columns
            base_vals = [source_ws.cell(row=r_src, column=c).value for c in range(1, schema.base_column_count + 1)]

            # Clean integer format for S.No and M
            if base_vals[0] is not None:
                try:
                    f = float(str(base_vals[0]).strip())
                    if f.is_integer():
                        base_vals[0] = int(f)
                except:
                    pass

            if len(base_vals) >= 13 and base_vals[12] is not None:
                try:
                    f = float(str(base_vals[12]).strip())
                    if f.is_integer():
                        base_vals[12] = int(f)
                except:
                    pass

            review_vals = [
                ev.ij_match,
                ev.kl_match,
                ev.tu_match,
                ev.dropped_synonyms,
                ev.col_o_validation,
                ev.review_flag,
                ev.eliminated_translit
            ]

            ws_out.append(base_vals + review_vals)
            out_r = ws_out.max_row
            c5 = ws_out.cell(row=out_r, column=5)
            if isinstance(c5.value, (datetime.datetime, datetime.date)):
                c5.number_format = 'd-m'

        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
        wb_out.save(output_path)
        return output_path
