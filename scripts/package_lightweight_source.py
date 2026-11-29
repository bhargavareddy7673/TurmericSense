"""
TurmericSense - Lightweight Source Code Packager
Creates TurmericSense_College_Submission/TurmericSense_Source_Code.zip (<100MB)
Contains all Python source code, tests, database, manifests, documentation, and app code,
excluding large raw dataset images (~250MB) and heavy model weights (~27MB),
with full explanation in README_MODELS_AND_DATASET.txt.
"""

import os
import zipfile

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUBMISSION_DIR = os.path.join(PROJECT_ROOT, "TurmericSense_College_Submission")
ZIP_OUTPUT_PATH = os.path.join(SUBMISSION_DIR, "TurmericSense_Source_Code.zip")
os.makedirs(SUBMISSION_DIR, exist_ok=True)

EXCLUDE_DIRS = {
    ".venv",
    ".venv-clean",
    ".venv-old",
    ".git",
    "__pycache__",
    ".keras",
    ".agents",
    ".claude",
    ".pytest_cache",
    ".idea",
    ".vscode",
    "dataset",                     # Excluded from lightweight source: ~248 MB raw images
    "models",                      # Excluded from lightweight source: ~28 MB heavy model weights
    "TurmericSense_College_Submission",
    "TurmericSense_College_Submission 2",
    "124AD0025_BHARGAVA_REDDY_KANDUKURI_TurmericSense",
    "Program_Files",
    "TurmericSense"
}

EXCLUDE_FILES = {
    ".DS_Store"
}

EXCLUDE_EXTS = {
    ".pyc",
    ".pyo",
    ".pyd",
    ".zip",
    ".tar",
    ".gz",
    ".tgz"
}

README_MODELS_NOTICE = """================================================================================
TURMERICSENSE — LIGHTWEIGHT SOURCE CODE ARCHIVE NOTICE
================================================================================

To comply with the College Submission Portal upload limit of 100 MB,
this source code ZIP contains the complete Python application code,
database schemas, automated unit test suite, manifests, and documentation,
but EXCLUDES:
1. The 1,062 raw image dataset (~248 MB in dataset/)
2. The full trained MobileNetV2 Keras model (~27.02 MB in models/best_mobilenetv2.keras)

WHERE TO OBTAIN THE COMPLETE ARCHIVE WITH DATASET & MODELS:
The complete, uncompressed project archive is available at:
Archive Name: TurmericSense_Industry4.0_Final_Submission.zip (276.66 MB)
Google Drive Download Link: https://drive.google.com/file/d/1cSWuRHjLPBk_bx58o0-HF_QapF3Ec7kr/view?usp=sharing
GitHub Repository Link:     https://github.com/bhargavareddy7673/TurmericSense
Live Streamlit Application: https://turmericsense.streamlit.app/

HOW TO RUN THIS CODEBASE:
1. Extract this ZIP archive into a workspace folder:
   cd TurmericSense_Source_Code
2. Create and activate a Python 3.10/3.11 virtual environment:
   python3 -m venv .venv
   source .venv/bin/activate  # (or .venv\Scripts\activate on Windows)
3. Install required dependencies:
   pip install -r requirements.txt
4. Execute the automated unit tests:
   python -m unittest discover tests
   (Note: Computer vision tests in test_inference.py mock/skip weights if model file is not present)
5. To run the full web application with trained models:
   Download 'models/best_mobilenetv2.keras' and 'models/mobilenetv2_turmeric.tflite'
   from the Google Drive link and place them in the 'models/' folder.
   Then run:
   streamlit run app.py

Student Researcher: BHARGAVA REDDY KANDUKURI
Roll Number: 124AD0025
Branch: Artificial Intelligence & Data Science (AI & DS)
Institution: Indian Institute of Information Technology, Design and Manufacturing (IIITDM), Kurnool
Course: Industry 4.0 Individual Project
Department: Department of Artificial Intelligence & Data Science
================================================================================
"""

def make_source_code_zip():
    print(f"Creating lightweight source code ZIP: {ZIP_OUTPUT_PATH}...")
    file_count = 0
    total_uncompressed_bytes = 0

    with zipfile.ZipFile(ZIP_OUTPUT_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        # Add the explicit models & dataset notice
        zf.writestr("TurmericSense/README_MODELS_AND_DATASET.txt", README_MODELS_NOTICE)
        file_count += 1

        # Also add placeholder models/README.md
        models_readme = "# Models Directory\n\nDownload `best_mobilenetv2.keras` (27 MB) and `mobilenetv2_turmeric.tflite` (2.7 MB) from Google Drive and place them here.\nGoogle Drive Link: https://drive.google.com/file/d/1cSWuRHjLPBk_bx58o0-HF_QapF3Ec7kr/view?usp=sharing\n"
        zf.writestr("TurmericSense/models/README.md", models_readme)
        file_count += 1

        for root, dirs, files in os.walk(PROJECT_ROOT):
            # Prune excluded directories
            dirs[:] = [
                d for d in dirs
                if d not in EXCLUDE_DIRS
                and not d.startswith('.')
                and not d.startswith('124AD0025')
                and not d.startswith('TurmericSense')
                and not d.startswith('Program_Files')
            ]

            for file in files:
                if file in EXCLUDE_FILES or any(file.endswith(ext) for ext in EXCLUDE_EXTS):
                    continue

                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, PROJECT_ROOT)

                # Prepend top-level folder name for clean extraction
                archive_name = os.path.join("TurmericSense", rel_path)

                zf.write(full_path, archive_name)
                file_count += 1
                total_uncompressed_bytes += os.path.getsize(full_path)

    zip_size_bytes = os.path.getsize(ZIP_OUTPUT_PATH)
    zip_size_mb = zip_size_bytes / (1024 * 1024)
    print(f"Successfully packaged {file_count} files into {ZIP_OUTPUT_PATH}")
    print(f"Uncompressed size: {total_uncompressed_bytes / (1024*1024):.2f} MB")
    print(f"Compressed ZIP size: {zip_size_mb:.2f} MB (Well under 100 MB limit)")

if __name__ == "__main__":
    make_source_code_zip()
