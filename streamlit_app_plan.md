# Implementation Plan: IDAF Streamlit Web App

## Goal Description
Build a no-code **Streamlit web application** (`app.py`) on top of the existing headless `Data analysis framework` so non-technical team members can drag-and-drop Excel files, run the 7-point linguistic audit and 13-gate verification suite, inspect flagged rows interactively, and download the reviewed QA workbook, clean 24-column submission, and text report with one click.

Because `AuditService`, `ExportService`, `DiffService`, and `TestRunner` are already decoupled from the CLI, **no business logic needs to be rewritten or duplicated**.

---

## User Review Required

> [!IMPORTANT]
> **Deployment Preference:** Please confirm how other teams will access the app:
> 1. **Internal VM / Shared Server (Recommended for sensitive client data):** Run `streamlit run app.py --server.port 8501 --server.address 0.0.0.0` on an internal machine/VM so teammates open it via browser (`http://<server-ip>:8501`).
> 2. **Local 1-Click Launcher (`run_app.bat`):** Double-click a `.bat` file on Windows to launch locally.
> 3. **Streamlit Community Cloud:** Hosted externally (only recommended if client spreadsheets are non-confidential).

---

## Proposed Changes

### 1. Dependencies
#### [MODIFY] [requirements.txt](file:///C:/Users/kesha/OneDrive/Desktop/IDAF/Data%20analysis%20framework/requirements.txt)
Add `streamlit>=1.32.0` to the project dependencies:
```text
openpyxl>=3.1.2
pandas>=2.0.0
pyyaml>=6.0
streamlit>=1.32.0
```

---

### 2. Streamlit UI Application
#### [NEW] `app.py` (in `Data analysis framework/`)
Create a clean, 2-tab Streamlit interface:

* **Tab 1: Audit & Verify**
  * **File Uploader:** Drag-and-drop `.xlsx` input (`st.file_uploader`).
  * **Language Selector:** `Tamil`, `Telugu`, or `Kannada` (with auto-suggestion from filename).
  * **Live Progress Bar:** Hooks `AuditService.run_audit(..., progress_callback=...)` directly into `st.progress()`.
  * **KPI Summary Cards:** `Total Entries`, `Clean 'OK' %`, `Flagged Rows`, `Core Word Loss`.
  * **Flagged Rows Table:** Interactive `st.dataframe` showing only flagged `S.No`, `Row`, and `Error` reason for quick review.
  * **13-Gate Verification Panel:** Runs `TestRunner().run_all(...)` and displays `✅ PASS` / `❌ FAIL` status for `TC-01` through `TC-13`.
  * **One-Click Downloads:**
    * `Reviewed QA Workbook (.xlsx)`
    * `Clean 24-Column Submission (.xlsx)`
    * `Audit Report (.txt)`
    * `Download All (.zip)`

* **Tab 2: Compare Two Files (Diff)**
  * Upload two `.xlsx` files and run `DiffService.compare_spreadsheets(...)` to inspect cell-by-cell changes in a clean table.

---

### 3. Optional 1-Click Windows Launcher
#### [NEW] `run_app.bat` (in `Data analysis framework/`)
```bat
@echo off
cd /d "%~dp0"
streamlit run app.py
pause
```

---

## Verification Plan

### Automated / CLI Checks
1. Install Streamlit in the environment:
   ```powershell
   pip install -r requirements.txt
   ```
2. Launch the app and verify it boots without import or runtime errors:
   ```powershell
   streamlit run app.py --server.headless true
   ```

### Manual Verification
1. Open `http://localhost:8501` in a browser.
2. Upload one of the finalized Batch 2–5 files (e.g., `Telugu_Batch 2,3, 4 & 5_Final_reviewed (1).xlsx`), select `Telugu`, and click **Run Audit**.
3. Confirm KPIs show `2,960` entries, `100.00% OK`, `0` flagged rows, and that all 3 download buttons produce valid files.
