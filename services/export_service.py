from typing import Dict, Any, Optional
from exporters.qa_workbook_writer import QAWorkbookWriter
from exporters.clean_submission_writer import CleanSubmissionWriter
from exporters.report_writer import ReportWriter

class ExportService:
    """Coordinates writing of QA reviewed workbooks, clean client files, and reports."""

    @staticmethod
    def export_all(
        audit_output: Dict[str, Any],
        qa_output_path: Optional[str] = None,
        clean_output_path: Optional[str] = None,
        report_output_path: Optional[str] = None
    ) -> Dict[str, str]:
        results = {}
        rows = audit_output["rows"]
        evaluations = audit_output["evaluations"]
        schema = audit_output["schema"]
        ws = audit_output["source_worksheet"]
        summary = audit_output["summary"]

        if qa_output_path:
            QAWorkbookWriter.write(qa_output_path, rows, evaluations, schema, ws)
            results["qa_workbook"] = qa_output_path

        if clean_output_path:
            CleanSubmissionWriter.write(clean_output_path, rows, schema, ws)
            results["clean_submission"] = clean_output_path

        if report_output_path:
            ReportWriter.write_text_report(summary, report_output_path)
            results["report"] = report_output_path

        return results
