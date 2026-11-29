================================================================================
TURMERICSENSE — FINAL COLLEGE SUBMISSION PACKAGE
Industry 4.0 B.Tech Capstone Major Project
================================================================================

PROJECT TITLE:
TurmericSense: AI-Based Turmeric Crop Health & Industry 4.0 Field Monitoring

STUDENT DETAILS:
Student Researcher: BHARGAVA REDDY KANDUKURI
Roll Number: 124AD0025
Branch: Artificial Intelligence & Data Science (AI & DS)
Degree: Bachelor of Technology (B.Tech)
Department: Department of Artificial Intelligence & Data Science
Course: Industry 4.0 Capstone Major Project
Academic Year: 2026

--------------------------------------------------------------------------------
1. PROJECT OVERVIEW
--------------------------------------------------------------------------------
TurmericSense is an end-to-end Cyber-Physical System (CPS) for precision turmeric
(Curcuma longa) agriculture. It integrates:
• MobileNetV2 Deep Learning: 97.50% test accuracy on 160 unseen holdout images
  across 5 diagnostic classes, with an exported 2.72 MB TensorFlow Lite model.
• Leaf-Focused Field Triage: Non-destructive organ verification (P(Foliage) >= 60%)
  and Shannon entropy ambiguity detection, preventing destructive rhizome uprooting.
• IoT Multi-Node Telemetry Simulation: 3 simulated ESP32 nodes (Zones A, B, C)
  streaming calibrated temperature, humidity, and soil moisture via MQTT JSON.
• Closed-Loop Smart Irrigation: Dual-threshold hysteresis pump actuation (<45% start,
  >=70% stop), high-moisture lockout (>78%), and emergency kill switch.
• Human-in-the-Loop (HITL) Governance: Semi-autonomous decision queue requiring
  farmer authorization for high-impact chemical sprays and pump activations.
• Agricultural Digital Twin: Interactive 2D spatial layouts and 3D topographical
  terrain models rendered via Plotly and synchronized bi-directionally with SQLite.
• 12-Page Streamlit Web Dashboard: Fully responsive agronomic command center.
• Automated Unit Testing: 32 / 32 unit and integration tests passing in 1.5s.

Note: IoT sensor telemetry, field actuators (drip pumps), and the Digital Twin are
software-simulated implementations designed to rigorously validate Cyber-Physical
feedback dynamics prior to physical hardware field deployment.

--------------------------------------------------------------------------------
2. SUBMISSION PACKAGE CONTENTS (FOLDER: TurmericSense_College_Submission/)
--------------------------------------------------------------------------------
All individual files in this folder are strictly under the 100 MB portal upload limit:

1. TurmericSense_Project_Report.pdf (~721 KB)
   Comprehensive academic major project report documenting system architecture,
   dataset hygiene, MobileNetV2 benchmarks, live application captures, automated
   test audits, and digital access links.

2. TurmericSense_Presentation.pptx (~640 KB)
   Professional 19-slide widescreen (16:9) academic viva presentation with embedded
   confusion matrices, training curves, architecture diagrams, and live UI captures.

3. TurmericSense_Project_Links.pdf (~5.1 KB)
   Official 1-page document detailing permitted Google Drive and GitHub cloud access
   links for complete project artifacts exceeding the portal upload cap.

4. TurmericSense_Source_Code.zip (~2.15 MB)
   Lightweight source code archive containing all Python source modules (src/),
   Streamlit app (app.py), SQLite database scripts, automated test suite (tests/),
   manifests (manifests/), scripts, and documentation.

5. Test_Results.pdf (~6.7 KB)
   Formal test execution audit verifying 100% pass rate (32/32 tests passed in 1.527s)
   across 8 subsystems, with class-by-class machine learning benchmarks.

6. Project_Architecture.pdf (~4.8 KB)
   Technical specification document detailing the 8-stage Cyber-Physical feedback
   loop, hardware protocols, and failsafe interlocks.

7. README_Submission.txt (this file)
   Master guide and index for evaluation faculty.

--------------------------------------------------------------------------------
3. COMPLETE PROJECT ARCHIVE (FOR GOOGLE DRIVE UPLOAD)
--------------------------------------------------------------------------------
Due to the inclusion of 1,062 uncompressed high-resolution botanical training images
(248 MB) and the full trained MobileNetV2 Keras model checkpoint (27.02 MB), the
complete production project archive totals:

• Archive Filename: TurmericSense_Industry4.0_Final_Submission.zip
• Archive File Size: 276.09 MB (289,502,606 bytes, 1,113 total files)
• Local Workspace Path:
  /Users/bhargavareddykandukuri/Downloads/TurmericSense/TurmericSense_Industry4.0_Final_Submission.zip

PERMITTED CLOUD & DEPLOYMENT ACCESS LINKS:
• Live Public Web Application (Streamlit Cloud):
  https://turmericsense.streamlit.app
  (Accessible directly from any browser without requiring login or installation)

• GitHub Project Repository:
  https://github.com/bhargavareddy7673/TurmericSense
  (Public repository containing complete source code, automated test suite, and models)

• Google Drive Download Link (Complete 276 MB Archive):
  [INSERT_YOUR_GOOGLE_DRIVE_DOWNLOAD_LINK_HERE]
  (Please replace this placeholder with your actual shareable Google Drive link
  after uploading TurmericSense_Industry4.0_Final_Submission.zip)

--------------------------------------------------------------------------------
4. COMPLIANCE WITH 100 MB PORTAL LIMITATION
--------------------------------------------------------------------------------
The institutional college submission portal enforces a 100 MB maximum file upload limit.
Under official faculty guidelines permitting cloud repository links for data exceeding
100 MB:
1. The complete uncompressed project archive (276.09 MB) is hosted on Google Drive.
2. The entire submission folder (including source code ZIP, PDFs, and PPTX) has been
   packaged into a single master archive:
   'TurmericSense_College_Submission_Under100MB.zip' (~3.5 MB),
   which is well below the 100 MB limit and ready for direct portal upload.

--------------------------------------------------------------------------------
5. QUICKSTART EXECUTION GUIDE
--------------------------------------------------------------------------------
To run the project locally on macOS, Linux, or Windows:

1. Extract the archive:
   unzip TurmericSense_Source_Code.zip
   cd TurmericSense

2. Create and activate a Python 3.10 or 3.11 virtual environment:
   python3 -m venv .venv
   source .venv/bin/activate       # macOS / Linux
   # OR on Windows:
   .venv\Scripts\activate

3. Install project dependencies:
   pip install -r requirements.txt

4. Run the automated test suite (32 tests):
   python -m unittest discover tests

5. Launch the Streamlit Web Application:
   streamlit run app.py
   (Opens automatically in your browser at http://localhost:8501)

--------------------------------------------------------------------------------
6. FACULTY VIVA DEMONSTRATION INSTRUCTIONS
--------------------------------------------------------------------------------
In the Streamlit application sidebar:
1. Navigate to '11. Demo Scenarios': 10 pre-configured, one-click faculty demo
   triggers are available to showcase all CPS workflows (Drought stress, Fungal surge,
   Hysteresis activation, High-moisture lockout, Emergency stop, HITL approval).
2. Navigate to '4. Digital Twin': Explore interactive 2D spatial overlays and 3D
   topographical terrain surface models.
3. Navigate to '2. Crop Health Vision': Test field images against the MobileNetV2
   classifier and Leaf-Focused Triage engine.

================================================================================
Prepared by: BHARGAVA REDDY KANDUKURI (Roll No: 124AD0025)
Branch: Artificial Intelligence & Data Science (AI & DS)
Department of Artificial Intelligence & Data Science
================================================================================
