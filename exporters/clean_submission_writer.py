import os
import datetime
from typing import List
import openpyxl
from models.row_entry import RowEntry
from models.schema_spec import SchemaSpec

class CleanSubmissionWriter:
    """Generates the clean client submission spreadsheet (24 columns, 0 review columns, pruned ghost rows)."""

    @staticmethod
    def write(
        output_path: str,
        rows: List[RowEntry],
        schema: SchemaSpec,
        source_ws: openpyxl.worksheet.worksheet.Worksheet
    ) -> str:
        wb_out = openpyxl.Workbook()
        ws_out = wb_out.active
        ws_out.title = "Sheet1"

        # Determine the 24 columns to keep (omitting Col 16 'Revision done' if present)
        if schema.has_revision_done:
            cols_to_keep = list(range(1, 16)) + list(range(17, 26))
        else:
            cols_to_keep = list(range(1, 25))

        # Write clean headers
        headers_24 = [source_ws.cell(row=1, column=c).value for c in cols_to_keep]
        ws_out.append(headers_24)

        for row in rows:
            r_src = row.row_index
            row_vals = [source_ws.cell(row=r_src, column=c).value for c in cols_to_keep]

            # Format S.No as clean integer
            if row_vals[0] is not None:
                try:
                    f = float(str(row_vals[0]).strip())
                    if f.is_integer():
                        row_vals[0] = int(f)
                except:
                    pass

            ws_out.append(row_vals)
            out_r = ws_out.max_row
            c5 = ws_out.cell(row=out_r, column=5)
            if isinstance(c5.value, (datetime.datetime, datetime.date)):
                c5.number_format = 'd-m'

        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
        wb_out.save(output_path)
        return output_path
