# Automated Revaluation System using OCR

This is a fully functional Flask project that performs local OCR extraction using PaddleOCR, evaluates student submissions against a JSON answer key, stores pass/fail results, and supports a revaluation workflow linking both teacher and student dashboards.

## Features
- Modular routes: `/login`, `/teacher_dashboard`, `/student_dashboard`, `/evaluate`, `/revaluate`, `/results`
- Login system for teacher and student (seed users: `teacher/teacher123`, `student/student123`)
- PaddleOCR-based text extraction from uploaded images
- Evaluation using `data/answer_key.json`
- Results stored in SQLite with pass/fail status
- Revaluation requests initiated by students and processed by teachers
- Responsive UI with animations, elegant teacher side nav, and colorful student dashboard

## Setup
1. Create and activate a virtual environment (recommended):
   - Windows PowerShell:
     ```powershell
     python -m venv .venv
     .venv\\Scripts\\Activate.ps1
     ```

2. Install dependencies:
  ```powershell
  pip install -r requirements.txt
  ```

   If `paddlepaddle` fails on Windows:
   - Ensure Python is a supported version for the chosen wheel.
   - Try installing the CPU wheel explicitly:
     ```powershell
     pip install paddlepaddle==3.2.1
     pip install paddleocr>=3.3
     ```
   - If it still fails, follow the official guide:
     https://www.paddlepaddle.org.cn/install/quick

3. Run the app:
   ```powershell
   python app.py
   ```

4. Open http://localhost:5000/login

## Usage
- Sign in as teacher to evaluate submissions and process revaluation.
- Sign in as student to view results and request revaluation.

## Notes
- Uploaded images are saved in `uploads/`.
- The app seeds default users on first run.
- Adjust `data/answer_key.json` to fit your subject and marking scheme.

### Troubleshooting OCR
- If the Evaluate page shows "OCR engine not available":
  - Verify installation: `pip show paddlepaddle paddleocr`
  - Reinstall CPU packages as shown above.
- If no text is extracted:
  - Try clearer, higher-resolution scans (avoid shadows and blur).
  - Prefer PNG/JPG over PDFs; for PDFs, ensure the first page contains text.
  - Check server logs; error messages will include actionable hints.
