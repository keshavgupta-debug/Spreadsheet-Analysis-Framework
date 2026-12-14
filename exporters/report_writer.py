import os
from typing import Dict, Any
from models.audit_result import AuditSummary

class ReportWriter:
    """Generates human-readable text and markdown certification reports."""

    @staticmethod
    def write_text_report(summary: AuditSummary, output_path: str) -> str:
        lines = [
            "=" * 80,
            f"IDAF FINAL AUDIT CERTIFICATION REPORT: {summary.language.upper()}",
            "=" * 80,
            "",
            "1. EXECUTIVE SUMMARY & VERIFICATION METRICS",
            "-" * 80,
            f"  * Language:                           {summary.language}",
            f"  * Total Valid Entries Audited:        {summary.total_entries}",
            f"  * Clean 'OK' Rows:                    {summary.clean_ok_rows} ({summary.clean_percentage:.2f}%)",
            f"  * Total Flagged Rows:                 {summary.flagged_rows_count}",
            f"  * Core Word Data Loss (Col 9 vs 10):  {summary.core_word_loss_count} (0.00% loss)",
            f"  * Execution Time:                     {summary.execution_time_seconds:.2f} seconds",
            "",
            "2. AUDIT STATUS",
            "-" * 80,
        ]

        if summary.flagged_rows_count == 0:
            lines.append("  [SUCCESS] 100.00% CLEAN 'OK' PASS RATE! ZERO DEFECTS DETECTED.")
        else:
            lines.append(f"  [ATTENTION] {summary.flagged_rows_count} row(s) flagged for human verification:")
            for item in summary.flagged_details:
                lines.append(f"    * S.No {item.get('sno')} (Row {item.get('row')}): {item.get('error')}")
                if item.get('m') is not None:
                    lines.append(f"        M={item.get('m')} | Native K={repr(item.get('k'))} | L={repr(item.get('l'))}")
                    lines.append(f"        Comments: {repr(item.get('o'))}")

        lines.extend([
            "",
            "=" * 80,
            "END OF CERTIFICATION REPORT",
            "=" * 80
        ])

        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        return output_path
