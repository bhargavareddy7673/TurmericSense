"""
TurmericSense - Final Submission Packaging Script
Packages the clean project workspace into TurmericSense_Industry4.0_Final_Submission.zip
excluding virtual environments, pycaches, and temporary files.
"""

import os
import zipfile

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZIP_FILENAME = "TurmericSense_Industry4.0_Final_Submission.zip"
ZIP_OUTPUT_PATH = os.path.join(PROJECT_ROOT, ZIP_FILENAME)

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
    "TurmericSense_College_Submission",
    "124AD0025_BHARGAVA_REDDY_KANDUKURI_TurmericSense",
    "Program_Files"
}

EXCLUDE_EXTS = {
    ".pyc",
    ".pyo",
    ".pyd",
    ".zip",
    ".tar",
    ".gz",
    ".DS_Store"
}

def make_submission_zip():
    print(f"Creating clean submission ZIP: {ZIP_OUTPUT_PATH}...")
    file_count = 0
    total_bytes = 0
    
    with zipfile.ZipFile(ZIP_OUTPUT_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(PROJECT_ROOT):
            # Prune excluded directories
            dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS and not d.startswith('.')]
            
            for file in files:
                if file in {ZIP_FILENAME, ".DS_Store"} or any(file.endswith(ext) for ext in EXCLUDE_EXTS):
                    continue
                    
                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, PROJECT_ROOT)
                
                # Double check to prevent bundling venv files
                if any(part in EXCLUDE_DIRS for part in rel_path.split(os.sep)):
                    continue
                    
                zf.write(full_path, arcname=os.path.join("TurmericSense", rel_path))
                file_count += 1
                total_bytes += os.path.getsize(full_path)
                
    zip_size_mb = os.path.getsize(ZIP_OUTPUT_PATH) / (1024 * 1024)
    print(f"Submission ZIP created successfully!")
    print(f"Files archived: {file_count}")
    print(f"Uncompressed total: {total_bytes / (1024 * 1024):.2f} MB")
    print(f"Compressed archive size: {zip_size_mb:.2f} MB")
    print(f"Location: {ZIP_OUTPUT_PATH}")

if __name__ == "__main__":
    make_submission_zip()
