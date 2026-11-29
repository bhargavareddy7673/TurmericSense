"""
TurmericSense - Final College Submission Packager (<100MB)
Packages the complete TurmericSense_College_Submission folder into:
TurmericSense_College_Submission_Under100MB.zip
"""

import os
import zipfile

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUBMISSION_DIR = os.path.join(PROJECT_ROOT, "TurmericSense_College_Submission")
FINAL_ZIP_PATH = os.path.join(PROJECT_ROOT, "TurmericSense_College_Submission_Under100MB.zip")

def package_submission():
    print(f"Packaging {SUBMISSION_DIR} into {FINAL_ZIP_PATH}...")
    file_count = 0
    total_bytes = 0

    with zipfile.ZipFile(FINAL_ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        for file in sorted(os.listdir(SUBMISSION_DIR)):
            if file.startswith(".") or file == "TurmericSense_College_Submission_Under100MB.zip":
                continue
            full_path = os.path.join(SUBMISSION_DIR, file)
            if os.path.isfile(full_path):
                archive_name = os.path.join("TurmericSense_College_Submission", file)
                zf.write(full_path, archive_name)
                size = os.path.getsize(full_path)
                file_count += 1
                total_bytes += size
                print(f"  + Added: {file} ({size / 1024:.1f} KB)")

    final_size = os.path.getsize(FINAL_ZIP_PATH)
    print(f"\nCreated: {FINAL_ZIP_PATH}")
    print(f"Total files included: {file_count}")
    print(f"Final archive size: {final_size / (1024*1024):.2f} MB ({final_size} bytes)")
    print(f"Under 100 MB Limit Check: {'PASSED' if final_size < 100 * 1024 * 1024 else 'FAILED'}")

if __name__ == "__main__":
    package_submission()
