"""
IDAF Modular Data Analysis & Verification Framework CLI
======================================================
Unified command-line interface for auditing, verifying, diffing, and exporting
multilingual speech/text datasets (Tamil, Telugu, Kannada).
"""

import sys
import os
import argparse
import json

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# Ensure package modules can be imported
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from services.audit_service import AuditService
from services.export_service import ExportService
from services.diff_service import DiffService
from verifiers.runner import TestRunner

def cmd_audit(args):
    """Executes the full 7-point audit on an input spreadsheet."""
    print("=" * 80)
    print(f"IDAF AUDIT ENGINE: {args.language.upper()}")
    print(f"Input: {args.input}")
    print("=" * 80)

    if not os.path.exists(args.input):
        print(f"❌ Error: Input file not found: {args.input}")
        sys.exit(1)

    service = AuditService()
    
    def on_progress(cur, total, msg):
        pct = (cur / total) * 100
        print(f"  [{pct:5.1f}%] {msg}")

    result = service.run_audit(
        excel_path=args.input,
        language=args.language,
        progress_callback=on_progress if args.verbose else None
    )

    summary = result["summary"]

    # Export deliverables
    qa_path = args.output
    clean_path = args.clean
    report_path = args.report

    exported = ExportService.export_all(
        audit_output=result,
        qa_output_path=qa_path,
        clean_output_path=clean_path,
        report_output_path=report_path
    )

    print("\n" + "=" * 80)
    print("AUDIT RESULTS SUMMARY")
    print("=" * 80)
    print(f"Total Entries:          {summary.total_entries}")
    print(f"Clean 'OK' Rows:        {summary.clean_ok_rows} ({summary.clean_percentage:.2f}%)")
    print(f"Flagged Rows Count:     {summary.flagged_rows_count}")
    print(f"Core Word Loss (0% exp):{summary.core_word_loss_count}")
    print(f"Execution Time:         {summary.execution_time_seconds:.2f}s")

    if summary.flagged_details:
        print(f"\nItemized Flagged Rows ({len(summary.flagged_details)}):")
        for item in summary.flagged_details:
            print(f"  * S.No {item.get('sno')} (Row {item.get('row')}): {item.get('error')}")

    print("\nDelivered Files:")
    for k, v in exported.items():
        print(f"  ✅ {k}: {v}")

def cmd_verify(args):
    """Executes the master 13-point test suite on a reviewed workbook."""
    print("=" * 80)
    print("IDAF VERIFICATION SUITE (13-GATE EDGE-CASE AUDIT)")
    print(f"Target: {args.file}")
    print("=" * 80)

    if not os.path.exists(args.file):
        print(f"❌ Error: File not found: {args.file}")
        sys.exit(1)

    runner = TestRunner()
    results = runner.run_all(
        reviewed_excel_path=args.file,
        source_excel_path=args.source,
        mirror_excel_path=args.mirror,
        expected_rows=args.expected_rows,
        expected_columns=args.expected_columns
    )

    passed_count = sum(1 for r in results if r.passed)
    failed_count = len(results) - passed_count

    print()
    for r in results:
        status_tag = "✅ PASS" if r.passed else "❌ FAIL"
        print(f"  [{status_tag}] {r.test_id} - {r.title}")
        print(f"         {r.summary}")
        if not r.passed and r.failing_rows:
            print(f"         Failing rows sample: {r.failing_rows[:10]}")
        if not r.passed and r.remediation:
            print(f"         Suggested fix: {r.remediation}")

    print("\n" + "=" * 80)
    if failed_count == 0:
        print(f"🏆 ALL {len(results)} TEST CASES PASSED WITH 100% INTEGRITY AND ZERO INCONSISTENCY!")
    else:
        print(f"⚠️ {failed_count} TEST FAILURE(S) DETECTED! {passed_count}/{len(results)} passed.")
    print("=" * 80)

def cmd_diff(args):
    """Compares two spreadsheets cell-by-cell."""
    print("=" * 80)
    print("IDAF FORENSIC CELL-BY-CELL DIFF")
    print(f"File 1: {args.file1}")
    print(f"File 2: {args.file2}")
    print("=" * 80)

    res = DiffService.compare_spreadsheets(args.file1, args.file2, max_check_rows=args.max_rows)
    print(f"Total Modified Cells: {res['total_differences']}")
    print(f"Modified Rows Count:  {res['modified_rows_count']}")

    if res['differences_by_sno']:
        print("\nSample Differences (First 15):")
        for sno, diffs in list(res['differences_by_sno'].items())[:15]:
            print(f"\n  S.No {sno} has {len(diffs)} change(s):")
            for d in diffs:
                print(f"    Col {d['col']} [{d['header']}]:")
                print(f"       File 1: {repr(d['file1_val'])}")
                print(f"       File 2: {repr(d['file2_val'])}")

def cmd_list_tests(args):
    """Lists all available test modules in the verification suite."""
    runner = TestRunner()
    tests = runner.list_tests()
    print("=" * 80)
    print(f"AVAILABLE VERIFIER TEST MODULES ({len(tests)} TOTAL)")
    print("=" * 80)
    for t in tests:
        print(f"  * {t['test_id']:<6} | {t['category']:<12} | {t['severity']:<8} | {t['title']}")

def main():
    parser = argparse.ArgumentParser(
        description="IDAF Data Analysis & Verification Framework",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    subparsers = parser.add_subparsers(dest="subcommand", help="Available subcommands")

    # 1. Audit Subcommand
    p_audit = subparsers.add_parser("audit", help="Run 7-point linguistic audit on a spreadsheet")
    p_audit.add_argument("--input", "-i", required=True, help="Path to input Excel spreadsheet")
    p_audit.add_argument("--language", "-l", default="Tamil", choices=["Tamil", "Telugu", "Kannada"], help="Language")
    p_audit.add_argument("--output", "-o", help="Path to save 32-column QA reviewed workbook")
    p_audit.add_argument("--clean", "-c", help="Path to save clean 24-column submission workbook")
    p_audit.add_argument("--report", "-r", help="Path to save text certification report")
    p_audit.add_argument("--verbose", "-v", action="store_true", help="Print live progress")
    p_audit.set_defaults(func=cmd_audit)

    # 2. Verify Subcommand
    p_verify = subparsers.add_parser("verify", help="Run master 13-point verification test suite")
    p_verify.add_argument("--file", "-f", required=True, help="Path to reviewed Excel spreadsheet to verify")
    p_verify.add_argument("--source", "-s", help="Optional path to source Excel file for bit-level parity")
    p_verify.add_argument("--mirror", "-m", help="Optional path to mirror Excel file for SHA-256 parity")
    p_verify.add_argument("--expected-rows", type=int, default=None, help="Optional expected total rows (auto-detected if omitted)")
    p_verify.add_argument("--expected-columns", type=int, default=None, help="Optional expected total columns (auto-detected if omitted)")
    p_verify.set_defaults(func=cmd_verify)

    # 3. Diff Subcommand
    p_diff = subparsers.add_parser("diff", help="Run cell-by-cell comparative diff between two files")
    p_diff.add_argument("--file1", "-f1", required=True, help="Path to first Excel spreadsheet")
    p_diff.add_argument("--file2", "-f2", required=True, help="Path to second Excel spreadsheet")
    p_diff.add_argument("--max-rows", type=int, default=None, help="Optional max rows to check (all rows if omitted)")
    p_diff.set_defaults(func=cmd_diff)

    # 4. List Tests Subcommand
    p_list = subparsers.add_parser("list-tests", help="List all 13 verification test modules")
    p_list.set_defaults(func=cmd_list_tests)

    args = parser.parse_args()
    if not args.subcommand:
        parser.print_help()
        sys.exit(0)

    args.func(args)

if __name__ == "__main__":
    main()
