# TurmericSense — Faculty Evaluation & Demonstration Guide
**Scripted Demonstration Walkthrough for B.Tech Viva & Individual Project Assessment**

---

## 1. Quick Demonstration Setup

1. Launch the web application:
   ```bash
   PYTHONPATH=. .venv/bin/streamlit run app.py
   ```
2. Open `http://localhost:8501` in your browser.
3. Keep the sidebar open to observe the quick status indicators.

---

## 2. Walkthrough of the 10 Reproducible Scenarios

Navigate to **⚙️ Settings & Demonstration Scenarios** to trigger any of the 10 one-click demonstrations:

### Scenario 1: Baseline Field Inspection
* **Action:** Click `🌿 Scenario 1: Healthy Turmeric Field Baseline`.
* **Demonstration Point:** Shows field microclimates at optimal levels (27.5°C, 72% Hum, 65% Soil Moisture) and all zones showing green health badges on the Digital Twin.

### Scenario 2: Deep Learning Disease Detection
* **Action:** Click `🔍 Scenario 2: AI Leaf Disease Detection (Leaf Blotch)`.
* **Demonstration Point:** Evaluates `Leaf Blotch00001.JPG`. Shows 99.5% confidence for Taphrina leaf blotch, passes foliage organ verification ($P(\text{Foliage}) \ge 60\%$), and recommends Copper Oxychloride 0.25% foliar spray.

### Scenario 3: Drought Stress & Soil Moisture Deficit
* **Action:** Click `☀️ Scenario 3: Drought Stress & Low Soil Moisture (<40%)`.
* **Demonstration Point:** Injects thermal stress in Zone C. Soil moisture drops to 37.0% (<45% minimum threshold), triggering a yellow warning banner and an alert notification.

### Scenario 4: High Humidity & Fungal Pathogen Inoculation Risk
* **Action:** Click `🌧️ Scenario 4: High Humidity & Fungal Disease Risk (>90%)`.
* **Demonstration Point:** Injects relative humidity of 92.5% in Zone A. Digital Twin marks Zone A as MEDIUM risk for Taphrina sporulation.

### Scenario 5: Closed-Loop Automatic Irrigation Cycle
* **Action:** Click `💧 Scenario 5: Closed-Loop Automatic Irrigation Cycle`.
* **Demonstration Point:** Soil moisture drops to 41.0% in Zone C. Because Zone C is in AUTOMATIC mode, the simulated water pump activates automatically. Advancing simulation cycles shows soil moisture increasing until 70% target moisture is achieved, after which the pump automatically turns OFF.

### Scenario 6: Human-in-the-Loop Approved Irrigation
* **Action:** Click `🤝 Scenario 6: Human-in-the-Loop Approved Irrigation`.
* **Demonstration Point:** Low soil moisture creates a pending proposal in **🤝 Human-in-the-Loop Control**. Click `✅ Authorize & Execute #...`. Demonstrates that the pump activates ONLY upon explicit farmer approval.

### Scenario 7: Farmer Rejection of Recommendation (Safety Governance)
* **Action:** Click `🚫 Scenario 7: Rejected Irrigation Recommendation`.
* **Demonstration Point:** In HITL page, click `❌ Reject Recommendation`. The system records the agronomist rejection rationale in the database and proves that the pump remains OFF.

### Scenario 8: IoT Sensor Hardware Disconnection Fault
* **Action:** Click `⚠️ Scenario 8: IoT Sensor Hardware Disconnection Fault`.
* **Demonstration Point:** Node ESP32-NODE-01 is placed in OFFLINE state. Demonstrates that the pump controller enters `SAFETY_LOCKOUT` mode and refuses to run automatic irrigation while sensor telemetry is unavailable.

### Scenario 9: Global Emergency Actuator Halt
* **Action:** Click `🛑 Scenario 9: Global Emergency Pump Stop Demonstration`.
* **Demonstration Point:** An active pump is running. Clicking `🚨 GLOBAL EMERGENCY STOP` instantly halts all actuators across all zones, logs a CRITICAL event, and locks down the field.

### Scenario 10: Digital Twin Live Multi-Zone Synchronization
* **Action:** Click `🌐 Scenario 10: Real-Time Digital Twin Live Synchronization`.
* **Demonstration Point:** Executes a full CPS cycle and navigates to **🌐 Digital Twin** to view synchronized 2D spatial layout and 3D terrain elevation models.
