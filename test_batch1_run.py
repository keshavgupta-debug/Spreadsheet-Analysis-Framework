"""
Test Run Orchestrator for IDAF Batch 1 (Tamil, Telugu, Kannada)
==============================================================
Runs the newly built modular framework on all 3 languages, writing ONLY
to the isolated 'test_run_outputs' folder without modifying existing files.
"""

import os
import sys
import time

# Add framework root to sys.path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from services.audit_service import AuditService
from services.export_service import ExportService
from verifiers.runner import TestRunner

OUTPUT_DIR = os.path.join(BASE_DIR, "test_run_outputs")
os.makedirs(OUTPUT_DIR, exist_ok=True)

BATCH1_INPUTS = [
    {
        "language": "Tamil",
        "input_path": r"C:\Users\kesha\OneDrive\Desktop\Tamil_Batch 1_File for submission_reviewed (1).xlsx",
        "qa_out": os.path.join(OUTPUT_DIR, "Tamil_test_reviewed.xlsx"),
        "clean_out": os.path.join(OUTPUT_DIR, "Tamil_test_clean_24col.xlsx"),
        "report_out": os.path.join(OUTPUT_DIR, "Tamil_test_report.txt")
    },
    {
        "language": "Telugu",
        "input_path": r"C:\Users\kesha\OneDrive\Desktop\IDAF\action items check\Telugu_Batch 1_File for submission.xlsx",
        "qa_out": os.path.join(OUTPUT_DIR, "Telugu_test_reviewed.xlsx"),
        "clean_out": os.path.join(OUTPUT_DIR, "Telugu_test_clean_24col.xlsx"),
        "report_out": os.path.join(OUTPUT_DIR, "Telugu_test_report.txt")
    },
    {
        "language": "Kannada",
        "input_path": r"C:\Users\kesha\OneDrive\Desktop\IDAF\action items check\Kannada_Batch 1_ File for submission.xlsx",
        "qa_out": os.path.join(OUTPUT_DIR, "Kannada_test_reviewed.xlsx"),
        "clean_out": os.path.join(OUTPUT_DIR, "Kannada_test_clean_24col.xlsx"),
        "report_out": os.path.join(OUTPUT_DIR, "Kannada_test_report.txt")
    }
]

def run():
    print("=" * 80)
    print("STARTING NON-DESTRUCTIVE ISOLATED TEST RUN ACROSS ALL 3 LANGUAGES")
    print(f"Output Directory: {OUTPUT_DIR}")
    print("=" * 80)

    audit_service = AuditService()
    test_runner = TestRunner()

    all_summaries = []
    all_verifications = {}

    total_start = time.time()

    for item in BATCH1_INPUTS:
        lang = item["language"]
        src = item["input_path"]
        print(f"\n>>> PROCESSING {lang.upper()} (Source: {os.path.basename(src)})")

        if not os.path.exists(src):
            print(f"❌ Error: Source file not found: {src}")
            continue

        # 1. Run Audit
        res = audit_service.run_audit(
            excel_path=src,
            language=lang
        )
        summary = res["summary"]
        all_summaries.append(summary)

        print(f"    Entries: {summary.total_entries} | Clean OK: {summary.clean_ok_rows} ({summary.clean_percentage:.2f}%)")
        print(f"    Flagged Rows: {summary.flagged_rows_count} | Core Word Loss: {summary.core_word_loss_count}")

        # 2. Export Deliverables to isolated test folder
        exported = ExportService.export_all(
            audit_output=res,
            qa_output_path=item["qa_out"],
            clean_output_path=item["clean_out"],
            report_output_path=item["report_out"]
        )
        print(f"    Exported test QA sheet:    {os.path.basename(item['qa_out'])}")
        print(f"    Exported test Clean sheet: {os.path.basename(item['clean_out'])}")
        print(f"    Exported test Report:      {os.path.basename(item['report_out'])}")

        # 3. Run 13-Point Verification Suite on the newly generated test QA sheet
        print(f"    Running 13-Point Edge-Case Verification Suite on {lang}...")
        expected_cols = 32 if lang == "Tamil" else 31
        test_results = test_runner.run_all(
            reviewed_excel_path=item["qa_out"],
            source_excel_path=src,
            expected_rows=summary.total_entries + 1,
            expected_columns=expected_cols
        )
        passed_tests = sum(1 for t in test_results if t.passed)
        all_verifications[lang] = {
            "total_tests": len(test_results),
            "passed_tests": passed_tests,
            "failed_tests": len(test_results) - passed_tests,
            "results": test_results
        }
        print(f"    Verification Suite: {passed_tests}/{len(test_results)} Tests PASSED.")

    total_time = time.time() - total_start

    # Print Final Consolidated Report
    print("\n" + "=" * 80)
    print("CONSOLIDATED BATCH 1 TEST RUN SUMMARY (ALL 3 LANGUAGES)")
    print("=" * 80)
    print(f"{'Language':<10} | {'Entries':<8} | {'Clean OK':<12} | {'Pass %':<8} | {'Loss':<6} | {'Verifiers (13)':<15}")
    print("-" * 80)
    for s in all_summaries:
        lang = s.language
        v = all_verifications.get(lang, {})
        v_str = f"{v.get('passed_tests', 0)}/{v.get('total_tests', 0)} PASS"
        print(f"{lang:<10} | {s.total_entries:<8} | {s.clean_ok_rows:<12} | {s.clean_percentage:>6.2f}% | {s.core_word_loss_count:<6} | {v_str:<15}")

    print("\n" + "=" * 80)
    print(f"TOTAL EXECUTION TIME: {total_time:.2f} seconds")
    print(f"All outputs safely saved to: {OUTPUT_DIR}")
    print("Zero existing files were touched or updated.")
    print("=" * 80)

if __name__ == "__main__":
    run()
