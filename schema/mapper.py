from typing import Any, List
import openpyxl
from models.row_entry import RowEntry
from models.schema_spec import SchemaSpec

class RowMapper:
    """Extracts raw Excel row cells and populates a strongly-typed RowEntry."""

    @staticmethod
    def map_row(ws: openpyxl.worksheet.worksheet.Worksheet, row_idx: int, schema: SchemaSpec) -> RowEntry:
        raw_vals = [ws.cell(row=row_idx, column=c).value for c in range(1, schema.base_column_count + 1)]
        
        # Parse clean S.No integer
        raw_sno = raw_vals[0] if len(raw_vals) > 0 else None
        clean_sno = None
        if raw_sno is not None:
            try:
                clean_sno = int(float(str(raw_sno).strip()))
            except:
                clean_sno = None

        # Parse M (No. of Synonyms)
        raw_m = ws.cell(row=row_idx, column=13).value
        clean_m = None
        if raw_m is not None and str(raw_m).strip() not in ("", "None", "nan", "-"):
            try:
                clean_m = int(float(str(raw_m).strip()))
            except:
                pass

        # Transliteration coordinates from schema
        val_t = ws.cell(row=row_idx, column=schema.col_t_index).value
        val_u = ws.cell(row=row_idx, column=schema.col_u_index).value

        return RowEntry(
            row_index=row_idx,
            sno=clean_sno,
            orig_source=ws.cell(row=row_idx, column=2).value,
            entry_script=ws.cell(row=row_idx, column=3).value,
            language=ws.cell(row=row_idx, column=4).value,
            mapping=ws.cell(row=row_idx, column=5).value,
            pos=ws.cell(row=row_idx, column=6).value,
            native_script=ws.cell(row=row_idx, column=7).value,
            native_after_sep=ws.cell(row=row_idx, column=8).value,
            core_word=ws.cell(row=row_idx, column=9).value,
            corrected_core_word=ws.cell(row=row_idx, column=10).value,
            synonyms=ws.cell(row=row_idx, column=11).value,
            corrected_synonyms=ws.cell(row=row_idx, column=12).value,
            no_of_synonyms=clean_m,
            error_categories=ws.cell(row=row_idx, column=14).value,
            comments=ws.cell(row=row_idx, column=15).value,
            revision_done=ws.cell(row=row_idx, column=16).value if schema.has_revision_done else None,
            en_client=ws.cell(row=row_idx, column=schema.en_client_col_index).value,
            translit_synonyms=val_t,
            translit_corr_synonyms=val_u,
            raw_cells=raw_vals
        )
