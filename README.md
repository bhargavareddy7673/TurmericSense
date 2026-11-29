# TurmericSense: AI-Based Turmeric Crop Health & Industry 4.0 Field Monitoring

**TurmericSense** is an Industry 4.0 Cyber-Physical System (CPS) designed for precision turmeric (*Curcuma longa*) crop health management. It integrates **MobileNetV2 deep learning computer vision**, **multi-node IoT telemetry**, **closed-loop smart irrigation automation**, **human-in-the-loop (HITL) agronomic decision support**, and an interactive **agricultural Digital Twin**.

---

## 1. Project Overview & Architecture

### Key Capabilities
1. **Edge Computer Vision:** Transfer-learned MobileNetV2 classifying 5 diagnostic categories with **97.50% test accuracy** on 160 unseen holdout images. Exported to a **2.72 MB TensorFlow Lite** model (`models/mobilenetv2_turmeric.tflite`).
2. **Leaf-Focused Field Triage:** Overcomes destructive rhizome uprooting by verifying foliage organ characteristics ($P(\text{Foliage}) \ge 60\%$) and re-normalizing probabilities to prevent confusion with soil artifacts.
3. **IoT Sensor Network Simulation:** Models 3 ESP32 nodes streaming calibrated temperature, relative humidity, and capacitive soil moisture via standard MQTT/JSON payloads.
4. **Closed-Loop Smart Irrigation:** Dual-threshold hysteresis control (<45% start, $\ge$70% stop) with water accounting (LPM), high-moisture protection lockout (>78%), and a global emergency kill switch.
5. **Human-in-the-Loop (HITL) Governance:** Semi-autonomous recommendation queue requiring farmer authorization for high-impact actions (pumps, chemical sprays).
6. **Agricultural Digital Twin:** Real-time 2D spatial layouts and 3D topographical microclimate models synchronized bi-directionally with SQLite state.
7. **Automated Audits & Reporting:** One-click CSV exports and official multi-page PDF generation via ReportLab.

---

## 2. Supported Diagnostic Classes

| Index | Class Name | Plant Organ | Condition | Agronomic Etiology / Symptoms |
|:---:|:---|:---:|:---:|:---|
| `0` | **Dry Leaf** | Foliage | Diseased / Stressed | Severe desiccation, drought stress, scorch margins, or advanced senescence |
| `1` | **Healthy Leaf** | Foliage | Healthy | Vigorous green canopy, intact venation, active photosynthesis |
| `2` | **Leaf Blotch** | Foliage | Diseased | *Taphrina maculans* fungal infection characterized by oblong yellow/brown lesions |
| `3` | **Rhizome Disease Root** | Rhizome / Root | Diseased | Underground soft rot / dry rot (*Pythium aphanidermatum* / *Fusarium*) |
| `4` | **Rhizome Healthy Root** | Rhizome / Root | Healthy | Intact subterranean rhizome structure with clean epidermis and firm flesh |

---

## 3. Dataset Hygiene & Deduplication

* **Total Dataset Archive:** 1,063 images (1000×1000 JPEG resolution)
* **Non-Destructive Deduplication:** Automated SHA-256 cryptographic bit-level hash scan identified 1 exact duplicate pair in `Rhizome Disease Root` (`Rhizome Disease Root00088.JPG` and `Rhizome Disease Root00089.JPG`).
* **Total Clean Dataset:** **1,062 unique images** partitioned via Stratified Sampling (Random State: 42):
  * **Train Set (70%):** 742 images
  * **Validation Set (15%):** 160 images
  * **Holdout Test Set (15%):** 160 images

---

## 4. Verified Evaluation Benchmarks (160 Unseen Test Images)

* **Overall Test Accuracy:** **97.50%**
* **Macro Average F1-Score:** **97.47%**
* **Weighted Average F1-Score:** **97.55%**
* **Exported TFLite Model Size:** **2.72 MB** (`models/mobilenetv2_turmeric.tflite`)

| Class Name | Precision | Recall | F1-Score | Support |
|:---|:---:|:---:|:---:|:---:|
| `Dry Leaf` | 100.00% | 93.55% | 96.67% | 31 |
| `Healthy Leaf` | 100.00% | 100.00% | 100.00% | 30 |
| `Leaf Blotch` | 100.00% | 100.00% | 100.00% | 30 |
| `Rhizome Disease Root` | 87.10% | 100.00% | 93.10% | 27 |
| `Rhizome Healthy Root` | 100.00% | 95.24% | 97.56% | 42 |

---

## 5. Directory Structure

```
TurmericSense/
├── app.py                             # 12-page Streamlit Industry 4.0 web application
├── requirements.txt                    # Project dependencies
├── README.md                           # Documentation
├── dataset/                            # Local portable 1,062-image dataset
├── manifests/                          # Data split manifests & class mappings
├── models/
│   ├── best_mobilenetv2.keras          # Full Keras model checkpoint (28.3 MB)
│   └── mobilenetv2_turmeric.tflite     # Edge-optimized MobileNetV2 (2.72 MB)
├── reports/                            # Evaluation artifacts & training plots
├── data/
│   ├── turmericsense.db                # SQLite database (10 relational tables)
│   └── uploads/                        # Uploaded field photos
├── src/                                # Modular backend subsystem
│   ├── database.py                     # SQLite schema migrations & CRUD
│   ├── dataset.py                      # Data loader with portable relative paths
│   ├── model.py                        # MobileNetV2 architecture setup
│   ├── train.py                        # Transfer learning & fine-tuning
│   ├── evaluate.py                     # Independent test set evaluation
│   ├── predict.py                      # Inference engine with image validation
│   ├── iot_simulation.py               # ESP32 3-node telemetry engine
│   ├── irrigation.py                   # Closed-loop smart irrigation controller
│   ├── hitl.py                         # Human-in-the-Loop decision support
│   ├── digital_twin.py                 # Virtual field spatial & 3D models
│   ├── cps_architecture.py             # Cyber-Physical System coordinator
│   └── reports.py                      # ReportLab PDF & CSV generators
├── tests/                              # Automated test suite (32 tests passing)
├── screenshots/                        # Live browser verification captures
└── docs/                               # Formal college submission package
    ├── Project_Report.pdf              # Comprehensive academic report
    ├── Project_Architecture.pdf        # System architecture specifications
    ├── User_Guide.md                   # Agronomist & farmer manual
    ├── Installation_Guide.md           # Setup instructions (Mac/Win/Linux)
    ├── Industry4.0_Concepts.md         # Academic concepts & source mappings
    ├── Faculty_Demo_Guide.md           # Scripted viva walkthrough (10 scenarios)
    ├── Viva_Questions_and_Answers.md   # Individual project examination Q&A
    ├── Test_Results.md                 # Complete test execution audit
    └── PROJECT_PROGRESS.md             # Milestone completion log
```

---

## 6. Setup & Execution Instructions

### A. Environment Setup
```bash
# Virtual environment using Python 3.10 or 3.11
python3.11 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### B. Run the Automated Unit Test Suite (32 Tests)
```bash
PYTHONPATH=. .venv/bin/python -m unittest discover tests
```

### C. Launch the 12-Page Streamlit Web Dashboard
```bash
PYTHONPATH=. .venv/bin/streamlit run app.py
```
Open your browser at **`http://localhost:8501`**.

---

## 7. 12 Integrated Navigation Modules

1. **🏠 Home Dashboard:** Overall field health index (%), active nodes, active pumps, and pending approval tasks.
2. **🔍 AI Disease Detection:** Photo upload or sample gallery with organ validation and chemical treatment advisories.
3. **🌐 Digital Twin:** 2D interactive spatial farm layout and 3D topographical microclimate model.
4. **🗺️ Field Monitoring:** Spatial crop health, soil attributes, and risk distributions across Zones A, B, and C.
5. **📡 IoT Sensor Monitoring:** Multi-node ESP32 telemetry with live time-series charts and MQTT JSON payload inspector.
6. **💧 Smart Irrigation:** Dual-threshold hysteresis control (<45% start / 70% stop) and Global Emergency Stop.
7. **🤝 Human-in-the-Loop Control:** Semi-autonomous recommendation queue with farmer authorize/reject audit trail.
8. **📜 Field History:** Filterable SQLite observation history with image previews and field notes.
9. **📊 Model Performance:** Dynamic benchmark validation from saved test artifacts (97.50% accuracy).
10. **📑 Reports & Export:** One-click CSV data exports and formal ReportLab PDF audit report generation.
11. **🏭 Industry 4.0 Architecture:** System data-flow diagram and 10-concept industrial mapping matrix.
12. **⚙️ Settings & Demonstration Scenarios:** 10 reproducible faculty viva scenarios and threshold calibration sliders.
