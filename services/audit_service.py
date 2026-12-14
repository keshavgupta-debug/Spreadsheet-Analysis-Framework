import time
from typing import List, Dict, Any, Optional, Callable
import openpyxl

from models.row_entry import RowEntry
from models.audit_result import RowAuditEvaluation, AuditSummary
from schema.detector import SchemaDetector
from schema.mapper import RowMapper
from rules.rule_core_words import CoreWordRule
from rules.rule_native_synonyms import NativeSynonymPipeRule
from rules.rule_strict_option_a import StrictOptionACommentRule
from rules.rule_transliterations import TransliterationRule
from rules.rule_error_categories import ErrorCategoryRule
from rules.rule_mapping_format import MappingFormatRule

class AuditService:
    """
    Headless Audit Service.
    Orchestrates ingestion, rule evaluation, and result aggregation.
    Supports optional progress callbacks: callback(current, total, message).
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.core_rule = CoreWordRule(self.config)
        self.native_rule = NativeSynonymPipeRule(self.config)
        self.comment_rule = StrictOptionACommentRule(self.config)
        self.translit_rule = TransliterationRule(self.config)
        self.category_rule = ErrorCategoryRule(self.config)
        self.mapping_rule = MappingFormatRule(self.config)

    def run_audit(
        self,
        excel_path: str,
        language: str = "Tamil",
        progress_callback: Optional[Callable[[int, int, str], None]] = None
    ) -> Dict[str, Any]:
        start_time = time.time()
        
        wb = openpyxl.load_workbook(excel_path, data_only=True)
        ws = wb.active

        # 1. Detect Schema
        schema = SchemaDetector.detect_from_worksheet(ws)

        # 2. Extract Valid Data Rows (Pruning ghost rows)
        total_data_rows = 0
        for r in range(2, ws.max_row + 1):
            sno = ws.cell(row=r, column=1).value
            core = ws.cell(row=r, column=9).value
            if sno is not None or core is not None:
                total_data_rows += 1
            else:
                break

        rows: List[RowEntry] = []
        evaluations: List[RowAuditEvaluation] = []
        flagged_details: List[Dict[str, Any]] = []
        data_loss_count = 0
        clean_ok_count = 0

        # 3. Process Rows
        for idx in range(total_data_rows):
            r = idx + 2
            row_entry = RowMapper.map_row(ws, r, schema)
            rows.append(row_entry)

            if progress_callback and (idx % 50 == 0 or idx == total_data_rows - 1):
                progress_callback(idx + 1, total_data_rows, f"Auditing row {r} (S.No {row_entry.sno})")

            row_errors: List[str] = []

            # Action 1: Core words
            res_core = self.core_rule.evaluate(row_entry)
            if res_core.get("data_loss"):
                data_loss_count += 1
            if res_core.get("error"):
                row_errors.append(res_core["error"])

            # Action 2: Native Synonyms & Strict Option A
            res_native = self.native_rule.evaluate(row_entry)
            dropped = res_native.get("dropped_words", [])
            res_comment = self.comment_rule.evaluate_dropped_words(dropped, row_entry.comments)

            if res_native.get("errors"):
                row_errors.extend(res_native["errors"])
            if res_comment.get("error"):
                row_errors.append(res_comment["error"])

            # Action 3: Transliterations
            res_translit = self.translit_rule.evaluate(row_entry)
            if res_translit.get("errors"):
                row_errors.extend(res_translit["errors"])

            # Action 4: Error categories
            res_cat = self.category_rule.evaluate(row_entry)
            if res_cat.get("status") == "reformatted" and res_cat.get("reformatted_text"):
                row_errors.append("Col N (Error categories) uses ',' instead of ' # '")

            # Action 5: Mapping format
            res_map = self.mapping_rule.evaluate(row_entry)
            if res_map.get("is_corrupted"):
                row_errors.append("Col E (Mapping) has corrupted timestamp ('00:00:00')")

            # Combined review flag
            is_ok = len(row_errors) == 0
            if is_ok:
                review_flag = "OK"
                clean_ok_count += 1
            else:
                review_flag = " # ".join(row_errors)
                flagged_details.append({
                    "sno": row_entry.sno,
                    "row": r,
                    "error": review_flag,
                    "m": row_entry.no_of_synonyms,
                    "k": row_entry.synonyms,
                    "l": row_entry.corrected_synonyms,
                    "o": row_entry.comments,
                    "t": row_entry.translit_synonyms,
                    "u": row_entry.translit_corr_synonyms
                })

            ev = RowAuditEvaluation(
                row_index=r,
                sno=row_entry.sno,
                ij_match=res_core["status"],
                kl_match="okay" if res_native["is_ok"] and res_comment["is_ok"] else "unmatched",
                tu_match=res_translit["status"],
                dropped_synonyms=" | ".join(dropped),
                col_o_validation=res_comment["status"],
                review_flag=review_flag,
                eliminated_translit=res_translit["eliminated"],
                is_ok=is_ok,
                errors=row_errors
            )
            evaluations.append(ev)

        exec_time = time.time() - start_time
        clean_pct = (clean_ok_count / max(1, total_data_rows)) * 100.0

        summary = AuditSummary(
            language=language,
            total_entries=total_data_rows,
            clean_ok_rows=clean_ok_count,
            flagged_rows_count=len(flagged_details),
            core_word_loss_count=data_loss_count,
            clean_percentage=clean_pct,
            flagged_details=flagged_details,
            execution_time_seconds=exec_time
        )

        return {
            "summary": summary,
            "rows": rows,
            "evaluations": evaluations,
            "schema": schema,
            "source_workbook": wb,
            "source_worksheet": ws
        }
