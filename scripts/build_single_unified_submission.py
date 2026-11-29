"""
TurmericSense - Single Unified College Submission Packager
Student: BHARGAVA REDDY KANDUKURI
Roll No: 124AD0025
Branch: Artificial Intelligence & Data Science (AI & DS)

Creates a single, self-contained ZIP (<100MB) containing:
1. Project Report (TurmericSense_Project_Report.pdf)
2. Presentation (TurmericSense_Presentation.pptx)
3. Project Links & Credentials (TurmericSense_Project_Links.pdf)
4. Program Files & Source Code (Program_Files/ + TurmericSense_Source_Code.zip)
5. Test Audit (Test_Results.pdf)
6. CPS Architecture Specifications (Project_Architecture.pdf)
7. Master Submission Guide (README_Submission.txt)
"""

import os
import sys
import shutil
import zipfile

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUBMISSION_DIR = os.path.join(PROJECT_ROOT, "TurmericSense_College_Submission")
UNIFIED_FOLDER = os.path.join(PROJECT_ROOT, "124AD0025_BHARGAVA_REDDY_KANDUKURI_TurmericSense")
UNIFIED_ZIP = os.path.join(PROJECT_ROOT, "124AD0025_BHARGAVA_REDDY_KANDUKURI_TurmericSense.zip")
ALT_ZIP_1 = os.path.join(PROJECT_ROOT, "TurmericSense_College_Submission_Under100MB.zip")
ALT_ZIP_2 = os.path.join(PROJECT_ROOT, "TurmericSense_Final_Submission_124AD0025.zip")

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
    "TurmericSense_College_Submission 2",
    "124AD0025_BHARGAVA_REDDY_KANDUKURI_TurmericSense",
    "Program_Files",
    "TurmericSense"
}

EXCLUDE_FILES = {
    ".DS_Store"
}

EXCLUDE_EXTS = {".pyc", ".pyo", ".pyd", ".zip", ".tar", ".gz", ".tgz"}

def build_unified_package():
    print("=" * 80)
    print("ASSEMBLING SINGLE UNIFIED COLLEGE SUBMISSION PACKAGE")
    print("Student: BHARGAVA REDDY KANDUKURI | Roll No: 124AD0025 | Branch: AI & DS")
    print("=" * 80)

    # 1. Prepare clean staging directory
    if os.path.exists(UNIFIED_FOLDER):
        shutil.rmtree(UNIFIED_FOLDER)
    os.makedirs(UNIFIED_FOLDER, exist_ok=True)

    # 2. Copy submission documents into unified folder
    doc_files = [
        "TurmericSense_Project_Report.pdf",
        "TurmericSense_Presentation.pptx",
        "TurmericSense_Project_Links.pdf",
        "Test_Results.pdf",
        "Project_Architecture.pdf",
        "README_Submission.txt",
        "TurmericSense_Source_Code.zip"
    ]
    for df in doc_files:
        src = os.path.join(SUBMISSION_DIR, df)
        dst = os.path.join(UNIFIED_FOLDER, df)
        if os.path.exists(src):
            shutil.copy2(src, dst)
            size_kb = os.path.getsize(dst) / 1024
            print(f"  + Added Document: {df:35s} ({size_kb:.1f} KB)")
        else:
            print(f"  ! Warning: {src} not found!")

    # 3. Create Program_Files directory inside unified folder
    prog_dir = os.path.join(UNIFIED_FOLDER, "Program_Files")
    os.makedirs(prog_dir, exist_ok=True)

    # Copy program files: app.py, requirements.txt, .python-version, runtime.txt, README.md, src/, tests/, models/, manifests/, reports/, .streamlit/
    for root, dirs, files in os.walk(PROJECT_ROOT):
        dirs[:] = [
            d for d in dirs
            if d not in EXCLUDE_DIRS
            and not d.startswith('.')
            and not d.startswith('124AD0025')
            and not d.startswith('TurmericSense')
            and not d.startswith('Program_Files')
        ]
        
        # Don't recurse into dataset bulk files; copy only dataset demonstration samples
        if "dataset" in root:
            # Only keep sample images
            continue

        for f in files:
            if f in EXCLUDE_FILES or any(f.endswith(ext) for ext in EXCLUDE_EXTS):
                continue
            full_path = os.path.join(root, f)
            rel_path = os.path.relpath(full_path, PROJECT_ROOT)
            dest_path = os.path.join(prog_dir, rel_path)
            os.makedirs(os.path.dirname(dest_path), exist_ok=True)
            shutil.copy2(full_path, dest_path)

    # Also copy demonstration sample images into Program_Files/dataset
    sample_dataset_dir = os.path.join(prog_dir, "dataset")
    for category in ["Dry Leaf", "Healthy Leaf", "Leaf Blotch", "Rhizome Disease Root", "Rhizome Healthy Root"]:
        cat_src = os.path.join(PROJECT_ROOT, "dataset", category)
        cat_dst = os.path.join(sample_dataset_dir, category)
        os.makedirs(cat_dst, exist_ok=True)
        if os.path.exists(cat_src):
            for img in sorted(os.listdir(cat_src)):
                if img.endswith((".JPG", ".jpg", ".jpeg", ".png")) and any(img.startswith(f"{category}0000{i}") for i in range(1, 8)):
                    shutil.copy2(os.path.join(cat_src, img), os.path.join(cat_dst, img))

    print(f"  + Added Program_Files directory with source code, models, tests, and demo gallery.")

    # 4. Create the Single Unified ZIP Archive
    print(f"\nCompressing into single unified ZIP: {UNIFIED_ZIP}...")
    file_count = 0
    total_uncompressed = 0

    with zipfile.ZipFile(UNIFIED_ZIP, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(UNIFIED_FOLDER):
            for file in files:
                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, PROJECT_ROOT)
                zf.write(full_path, rel_path)
                file_count += 1
                total_uncompressed += os.path.getsize(full_path)

    zip_size_bytes = os.path.getsize(UNIFIED_ZIP)
    zip_size_mb = zip_size_bytes / (1024 * 1024)

    # 5. Copy to alternative file names for convenience
    shutil.copy2(UNIFIED_ZIP, ALT_ZIP_1)
    shutil.copy2(UNIFIED_ZIP, ALT_ZIP_2)

    print("\n" + "=" * 80)
    print(f"SINGLE UNIFIED ZIP CREATED SUCCESSFULLY!")
    print(f"Primary Archive:     {UNIFIED_ZIP}")
    print(f"Portal Name Copy 1:  {ALT_ZIP_1}")
    print(f"Portal Name Copy 2:  {ALT_ZIP_2}")
    print(f"Total Enclosed Files: {file_count}")
    print(f"Uncompressed Size:   {total_uncompressed / (1024*1024):.2f} MB")
    print(f"Compressed ZIP Size: {zip_size_mb:.2f} MB ({zip_size_bytes} bytes)")
    print(f"Under 100 MB Limit Check: {'PASSED' if zip_size_mb < 100 else 'FAILED'}")
    print("=" * 80)

if __name__ == "__main__":
    build_unified_package()
