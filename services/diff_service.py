from typing import Dict, Any, List, Optional
import openpyxl

class DiffService:
    """Performs cell-by-cell forensic comparison between two spreadsheets."""

    @staticmethod
    def compare_spreadsheets(file1: str, file2: str, max_check_rows: Optional[int] = None) -> Dict[str, Any]:
        wb1 = openpyxl.load_workbook(file1, data_only=True)
        ws1 = wb1.active
        wb2 = openpyxl.load_workbook(file2, data_only=True)
        ws2 = wb2.active

        diff_count = 0
        diff_rows: Dict[Any, List[Dict[str, Any]]] = {}

        max_r = min(ws1.max_row, ws2.max_row) if max_check_rows is None else min(ws1.max_row, ws2.max_row, max_check_rows)
        max_c = min(ws1.max_column, ws2.max_column)

        for r in range(2, max_r + 1):
            sno = ws1.cell(row=r, column=1).value
            row_diffs = []

            for c in range(1, max_c + 1):
                v1 = ws1.cell(row=r, column=c).value
                v2 = ws2.cell(row=r, column=c).value

                s1 = "" if v1 is None else str(v1).strip()
                s2 = "" if v2 is None else str(v2).strip()

                # Float normalization
                try:
                    if float(s1) == float(s2):
                        continue
                except:
                    pass

                if s1 != s2:
                    h = ws1.cell(row=1, column=c).value
                    row_diffs.append({
                        "col": c,
                        "header": h,
                        "file1_val": v1,
                        "file2_val": v2
                    })
                    diff_count += 1

            if row_diffs:
                diff_rows[sno] = row_diffs

        return {
            "total_differences": diff_count,
            "modified_rows_count": len(diff_rows),
            "differences_by_sno": diff_rows
        }
