# TurmericSense — End-User & Agronomist Guide
**AI-Powered Turmeric Disease Diagnosis & Industry 4.0 Field Monitoring**

---

## 1. Introduction

TurmericSense is an Industry 4.0 Cyber-Physical Agriculture prototype designed for turmeric (*Curcuma longa*) farmers, farm managers, and plant pathologists. It merges **MobileNetV2 deep learning computer vision** with **multi-zone IoT telemetry**, **closed-loop irrigation automation**, **human-in-the-loop (HITL) decision support**, and a **simulation-based Digital Twin**.

---

## 2. Navigating the Web Dashboard

The web application contains 12 navigation modules available in the left sidebar:

| Page | Primary Purpose | How to Use |
|:---|:---|:---|
| **🏠 Home Dashboard** | Executive summary | Monitor overall field health (%), active nodes, active pumps, and pending approval tasks. |
| **🔍 AI Disease Detection** | Computer vision diagnosis | Upload field photos or choose samples from the gallery. Enable **Leaf-Focused Triage** for standing crops. |
| **🌐 Digital Twin** | Virtual field mirror | Switch between the **2D Interactive Spatial Model** and the **3D Topographical Microclimate Model**. |
| **🗺️ Field Monitoring** | Zonal crop health | Review soil type, area, and spatial disease incidence across Zones A, B, and C. |
| **📡 IoT Sensor Monitoring** | Microclimate telemetry | Inspect ESP32 telemetry (Temp, Humidity, Soil Moisture). Inject simulated node faults for testing. |
| **💧 Smart Irrigation** | Automated water control | View pump states, switch between AUTOMATIC, MANUAL, and HITL modes, or trigger Emergency Stop. |
| **🤝 Human-in-the-Loop** | Agronomic governance | Review system-generated irrigation/spray proposals. Click **Authorize & Execute** or **Reject**. |
| **📜 Field History** | Observation logbook | Filter past diagnoses by zone and date. Inspect confidence scores and field notes. |
| **📊 Model Performance** | Benchmark validation | Dynamic test accuracy (97.50%), confusion matrices, per-class F1 scores, and training curves. |
| **📑 Reports & Export** | Data analytics & audits | Download official multi-page **PDF Agronomic Audit Reports** and raw CSV data streams. |
| **🏭 Industry 4.0 Arch** | Cyber-Physical flow | Review the 8-stage closed feedback loop and detailed industrial concepts matrix. |
| **⚙️ Settings & Scenarios** | Faculty demo & limits | Run 10 one-click demonstration scenarios and calibrate environmental alert thresholds. |

---

## 3. Step-by-Step AI Diagnosis Guide

### How to Diagnose a Turmeric Leaf Photo:
1. Navigate to **🔍 AI Disease Detection**.
2. Keep **🌿 Enable Leaf-Focused Field Triage** checked.
3. Choose **📁 Upload Custom Photo** to upload your own leaf image, or select **🖼️ Use Sample Test Gallery** to test with verified benchmark images.
4. The system executes inference and outputs:
   - **Primary AI Diagnosis** (e.g. *Leaf Blotch*, *Healthy Leaf*, *Dry Leaf*).
   - **Confidence Percentage** and **Organ Verification** (checks that foliage feature mass $\ge 60\%$).
   - **Actionable Chemical Advisory** (e.g., Copper Oxychloride 0.25% dosage for Taphrina leaf blotch).
5. In the bottom card, select the destination field zone (Zone A, B, or C), enter field notes, and click **💾 Save Observation to Database**.

---

## 4. Understanding Closed-Loop Irrigation Automation

TurmericSense implements **dual-threshold hysteresis control**:
* **Start Threshold (45.0% Soil Moisture):** When soil moisture drops below 45%, the pump automatically activates.
* **Stop Threshold (70.0% Soil Moisture):** The pump continues operating until moisture reaches 70%, then halts automatically.
* **Safety Lockouts:**
  - **High-Moisture Lockout (>78%):** Prevents pump operation if soil is already saturated, preventing *Pythium* rhizome rot.
  - **Sensor Fault Lockout:** If an ESP32 node goes OFFLINE, the pump refuses to run in AUTOMATIC mode.
  - **Maximum Runtime:** Pumps automatically halt if running continuously for >15 minutes.
  - **Emergency Stop:** A prominent global kill-switch immediately shuts down all actuators across all zones.

---

## 5. Human-in-the-Loop (HITL) Workflow

When the system operates in **HUMAN_APPROVAL** mode:
1. Low soil moisture or a high-confidence disease detection triggers an agronomic recommendation.
2. The proposal appears in **🤝 Human-in-the-Loop Control** with:
   - Target zone.
   - Proposed action (e.g., *12-minute drip irrigation, approx 180 Liters*).
   - Specific agronomic justification and environmental sensor readings.
3. The farmer reviews the recommendation:
   - **Approve:** The pump activates and the action is recorded in the audit log.
   - **Reject:** The recommendation is declined, the pump remains OFF, and the rejection rationale is logged.
