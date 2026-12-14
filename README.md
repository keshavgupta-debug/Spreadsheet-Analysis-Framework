# IDAF Data Analysis & Verification Framework (Streamlit App)

No-code web interface for running the 7-point linguistic audit, 13-gate verification suite, and iteration comparison on Indic dictionary Excel files (**Tamil**, **Telugu**, **Kannada**).

## Quick Start (For Colleagues)

1. **Clone the repository:**
   ```bash
   git clone https://github.com/keshavgupta-debug/Spreadsheet-Analysis-Framework.git
   cd Spreadsheet-Analysis-Framework
   ```

2. **Install dependencies (once):**
   ```bash
   pip install -r requirements.txt
   ```

3. **Launch the app:**
   Double-click `run_app.bat` (or run `python -m streamlit run app.py` in terminal).
   It will open in your browser at `http://localhost:8501`.

## Features
* **Audit & Verify:** Upload `.xlsx`, run the 7-point audit + 13-gate verification, inspect flagged rows, and download the QA reviewed `.xlsx`, clean 24-column `.xlsx`, and text report.
* **Compare Two Files:** Upload previous and new iterations to see column-wise error count improvements.
