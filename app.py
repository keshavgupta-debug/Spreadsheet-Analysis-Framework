"""
IDAF Data Analysis & Verification Framework — Streamlit Web App
===============================================================
Local no-code web interface for uploading Excel spreadsheets, running the
7-point linguistic audit + 13-gate verification suite, and downloading results.
"""

import io
import os
import sys
import tempfile
import zipfile
import pandas as pd
import streamlit as st

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from services.audit_service import AuditService
from services.export_service import ExportService
from services.diff_service import DiffService
from verifiers.runner import TestRunner


st.set_page_config(
    page_title="IDAF Data Analysis & QA Framework",
    page_icon="📊",
    layout="wide",
)

st.title("📊 IDAF Data Analysis & Verification Framework")
st.caption("Upload Indic dictionary Excel files (Tamil, Telugu, Kannada) to run the 7-point audit, 13-gate verification, and export deliverables.")


def infer_language(filename: str) -> str:
    lower = filename.lower()
    if "telugu" in lower:
        return "Telugu"
    if "kannada" in lower:
        return "Kannada"
    return "Tamil"


tab_audit, tab_diff = st.tabs(["🔍 Audit & Verify", "⚖️ Compare Two Files (Diff)"])

with tab_audit:
    uploaded_file = st.file_uploader(
        "Upload Excel File (.xlsx)",
        type=["xlsx"],
        key="audit_upload",
    )

    col_lang, col_opts = st.columns([1, 2])
    default_lang = infer_language(uploaded_file.name) if uploaded_file else "Tamil"
    lang_options = ["Tamil", "Telugu", "Kannada"]
    with col_lang:
        language = st.selectbox(
            "Language",
            options=lang_options,
            index=lang_options.index(default_lang),
        )
    with col_opts:
        run_verify = st.checkbox("Run 13-Gate Verification Suite", value=True)

    if uploaded_file is not None and st.button("🚀 Run Audit", type="primary"):
        stem = os.path.splitext(uploaded_file.name)[0]

        with tempfile.TemporaryDirectory() as tmpdir:
            input_path = os.path.join(tmpdir, uploaded_file.name)
            qa_path = os.path.join(tmpdir, f"{stem}_reviewed.xlsx")
            clean_path = os.path.join(tmpdir, f"{stem}_clean_24col.xlsx")
            report_path = os.path.join(tmpdir, f"{stem}_report.txt")

            with open(input_path, "wb") as f:
                f.write(uploaded_file.getbuffer())

            progress_bar = st.progress(0, text="Starting audit...")

            def on_progress(cur: int, total: int, msg: str):
                pct = min(1.0, cur / max(1, total))
                progress_bar.progress(pct, text=msg)

            audit_service = AuditService()
            result = audit_service.run_audit(
                excel_path=input_path,
                language=language,
                progress_callback=on_progress,
            )
            progress_bar.progress(1.0, text="Audit complete! Exporting deliverables...")

            ExportService.export_all(
                audit_output=result,
                qa_output_path=qa_path,
                clean_output_path=clean_path,
                report_output_path=report_path,
            )

            verify_results = []
            if run_verify:
                runner = TestRunner()
                verify_results = runner.run_all(
                    reviewed_excel_path=qa_path,
                    source_excel_path=input_path,
                )

            with open(qa_path, "rb") as f:
                qa_bytes = f.read()
            with open(clean_path, "rb") as f:
                clean_bytes = f.read()
            with open(report_path, "rb") as f:
                report_bytes = f.read()

            zip_buf = io.BytesIO()
            with zipfile.ZipFile(zip_buf, "w", zipfile.ZIP_DEFLATED) as zf:
                zf.writestr(f"{stem}_reviewed.xlsx", qa_bytes)
                zf.writestr(f"{stem}_clean_24col.xlsx", clean_bytes)
                zf.writestr(f"{stem}_report.txt", report_bytes)
            zip_buf.seek(0)

            st.session_state["audit_output"] = {
                "stem": stem,
                "summary": result["summary"],
                "verify_results": verify_results,
                "qa_bytes": qa_bytes,
                "clean_bytes": clean_bytes,
                "report_bytes": report_bytes,
                "zip_bytes": zip_buf.getvalue(),
            }
            progress_bar.empty()

    if "audit_output" in st.session_state:
        out = st.session_state["audit_output"]
        stem = out["stem"]
        summary = out["summary"]
        verify_results = out["verify_results"]
        qa_bytes = out["qa_bytes"]
        clean_bytes = out["clean_bytes"]
        report_bytes = out["report_bytes"]
        zip_bytes = out["zip_bytes"]

        st.success(f"Completed in {summary.execution_time_seconds:.2f}s")

        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Total Entries", f"{summary.total_entries:,}")
        k2.metric("Clean 'OK' Rows", f"{summary.clean_ok_rows:,} ({summary.clean_percentage:.2f}%)")
        k3.metric("Flagged Rows", f"{summary.flagged_rows_count:,}")
        k4.metric("Core Word Loss", f"{summary.core_word_loss_count:,}")

        st.subheader("📥 Download Deliverables")
        d1, d2, d3, d4 = st.columns(4)
        d1.download_button(
            "QA Reviewed (.xlsx)",
            data=qa_bytes,
            file_name=f"{stem}_reviewed.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        d2.download_button(
            "Clean 24-Col (.xlsx)",
            data=clean_bytes,
            file_name=f"{stem}_clean_24col.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        d3.download_button(
            "Audit Report (.txt)",
            data=report_bytes,
            file_name=f"{stem}_report.txt",
            mime="text/plain",
        )
        d4.download_button(
            "Download All (.zip)",
            data=zip_bytes,
            file_name=f"{stem}_deliverables.zip",
            mime="application/zip",
        )

        st.subheader(f"🚩 Flagged Rows ({summary.flagged_rows_count})")
        if summary.flagged_details:
            flagged_df = pd.DataFrame([
                {
                    "S.No": item.get("sno"),
                    "Excel Row": item.get("row"),
                    "Error": item.get("error"),
                    "M": item.get("m"),
                    "Col K (Synonyms)": item.get("k"),
                    "Col L (Corrected)": item.get("l"),
                    "Col O (Comments)": item.get("o"),
                }
                for item in summary.flagged_details
            ])
            st.dataframe(flagged_df, use_container_width=True, hide_index=True)
        else:
            st.info("🎉 Zero flagged rows! 100.00% clean.")

        if verify_results:
            passed_cnt = sum(1 for r in verify_results if r.passed)
            st.subheader(f"🛡️ 13-Gate Verification Suite ({passed_cnt}/{len(verify_results)} Passed)")
            gate_df = pd.DataFrame([
                {
                    "Gate": r.test_id,
                    "Check": r.title,
                    "Status": "✅ PASS" if r.passed else "❌ FAIL",
                    "Summary": r.summary,
                    "Failing Rows (Sample)": ", ".join(map(str, r.failing_rows[:10])) if r.failing_rows else "-",
                    "Suggested Fix": r.remediation or "-",
                }
                for r in verify_results
            ])
            st.dataframe(gate_df, use_container_width=True, hide_index=True)


with tab_diff:
    st.write("Compare an older file and a newer file to see how many errors were fixed in each column.")
    c1, c2, c3 = st.columns([2, 2, 1])
    with c1:
        f1 = st.file_uploader("File 1 (Previous Iteration)", type=["xlsx"], key="diff_f1")
    with c2:
        f2 = st.file_uploader("File 2 (New Iteration)", type=["xlsx"], key="diff_f2")
    with c3:
        diff_lang = st.selectbox("Language", options=["Tamil", "Telugu", "Kannada"], key="diff_lang")

    def count_errors_by_column(flagged_details):
        counts = {
            "Col J (Core Word Loss)": 0,
            "Col L (Native Synonym Pipes)": 0,
            "Col M (No. of Synonyms Mismatch)": 0,
            "Col O (Missing Dropped Synonyms)": 0,
            "Col T / U (Transliteration Pipes)": 0,
        }
        for item in flagged_details:
            err = item.get("error", "")
            if "Core word lost" in err:
                counts["Col J (Core Word Loss)"] += 1
            if "L pipe mismatch" in err or "Col L has synonyms" in err:
                counts["Col L (Native Synonym Pipes)"] += 1
            if "M is " in err:
                counts["Col M (No. of Synonyms Mismatch)"] += 1
            if "Col O missing" in err:
                counts["Col O (Missing Dropped Synonyms)"] += 1
            if "TU pipe mismatch" in err or "Col U has transliterations" in err:
                counts["Col T / U (Transliteration Pipes)"] += 1
        return counts

    if f1 is not None and f2 is not None and st.button("📊 Compare Error Counts", type="primary"):
        with tempfile.TemporaryDirectory() as tmpdir:
            p1 = os.path.join(tmpdir, "prev.xlsx")
            p2 = os.path.join(tmpdir, "new.xlsx")
            with open(p1, "wb") as out1:
                out1.write(f1.getbuffer())
            with open(p2, "wb") as out2:
                out2.write(f2.getbuffer())

            svc = AuditService()
            res1 = svc.run_audit(p1, language=diff_lang)["summary"]
            res2 = svc.run_audit(p2, language=diff_lang)["summary"]

            k1, k2, k3 = st.columns(3)
            k1.metric(
                "Flagged Rows",
                f"{res2.flagged_rows_count:,}",
                delta=f"{res2.flagged_rows_count - res1.flagged_rows_count:+,} vs prev ({res1.flagged_rows_count:,})",
                delta_color="inverse",
            )
            k2.metric(
                "Clean 'OK' %",
                f"{res2.clean_percentage:.2f}%",
                delta=f"{res2.clean_percentage - res1.clean_percentage:+.2f}%",
            )
            k3.metric(
                "Core Word Loss",
                f"{res2.core_word_loss_count:,}",
                delta=f"{res2.core_word_loss_count - res1.core_word_loss_count:+,} vs prev ({res1.core_word_loss_count:,})",
                delta_color="inverse",
            )

            c_prev = count_errors_by_column(res1.flagged_details)
            c_new = count_errors_by_column(res2.flagged_details)

            comp_df = pd.DataFrame([
                {
                    "Column / Check": col,
                    "Previous Errors": c_prev[col],
                    "New Errors": c_new[col],
                    "Change": c_new[col] - c_prev[col],
                }
                for col in c_prev
            ])
            st.subheader("Column-Wise Error Breakdown")
            st.dataframe(comp_df, use_container_width=True, hide_index=True)
