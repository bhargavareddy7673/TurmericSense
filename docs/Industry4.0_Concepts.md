# TurmericSense — Industry 4.0 Concepts & Academic Mapping
**Comprehensive Technical Alignment for B.Tech Industry 4.0 Individual Project**

---

## 1. Executive Summary

Industry 4.0 (the Fourth Industrial Revolution) represents the digital transformation of physical systems through interconnectivity, automation, machine learning, and real-time data exchange. In **TurmericSense**, these principles are applied to precision agriculture (*Agriculture 4.0*), solving chronic crop loss caused by *Taphrina maculans* (leaf blotch) and *Pythium aphanidermatum* (rhizome rot).

---

## 2. Industry 4.0 Core Technologies Matrix

| Industry 4.0 Pillar | Definition | Implementation in TurmericSense | Source Code Module | Agronomic & Industrial Impact |
|:---|:---|:---|:---|:---|
| **Artificial Intelligence (AI)** | Computational models simulating human cognition and decision-making. | Fine-tuned MobileNetV2 architecture classifying 5 turmeric crop health conditions with 97.50% test accuracy. | `src/model.py`, `src/predict.py` | Eliminates reliance on scarce plant pathology experts; enables rapid diagnosis. |
| **Deep Learning & Computer Vision** | Multi-layered convolutional neural networks learning hierarchical visual representations. | 2-phase transfer learning on MobileNetV2 with inverted residual bottlenecks and depthwise separable convolutions. | `src/model.py`, `src/train.py` | Distinguishes subtle necrotic blotches from physiological drought senescence. |
| **Internet of Things (IoT)** | Interconnected physical devices streaming continuous telemetry over standard network protocols. | Simulated 3-node ESP32 edge deployment streaming temperature, humidity, and capacitive soil moisture telemetry via JSON/MQTT. | `src/iot_simulation.py` | Continuous microclimate surveillance replacing manual soil sampling. |
| **Cyber-Physical Systems (CPS)** | Systems integrating computational algorithms with physical processes via a closed feedback loop. | Physical field environment $\leftrightarrow$ IoT sensors $\leftrightarrow$ AI & rule engine $\leftrightarrow$ Actuator (water pump) $\leftrightarrow$ Moisture update $\leftrightarrow$ Digital Twin. | `src/cps_architecture.py` | Autonomous closed-loop feedback control maintaining optimal root-zone moisture. |
| **Digital Twin** | Virtual software replica of a physical asset updating continuously from real-world data. | Interactive 2D spatial layout and 3D topographical microclimate model synchronized bi-directionally with SQLite database. | `src/digital_twin.py` | Real-time situational awareness and spatial threat assessment across Zones A, B, and C. |
| **Smart Automation & Feedback Control** | Automated execution of actions based on sensory feedback without manual intervention. | Dual-threshold hysteresis control (<45% start, $\ge$70% stop) with water consumption metering (LPM) and runtime limits. | `src/irrigation.py` | Saves up to 40% irrigation water, averting both drought stress and waterlogging root rot. |
| **Human-in-the-Loop (HITL)** | Governance model integrating human oversight into autonomous workflows to ensure safety and accountability. | Semi-autonomous decision-support queue requiring farmer authorization for high-impact actions (pumps, fungicide sprays). | `src/hitl.py` | Fuses AI analytical speed with farmer domain expertise and environmental common sense. |
| **Human-Machine Interface (HMI)** | User interface connecting an operator to an industrial cyber-physical automation system. | 12-page Streamlit web dashboard featuring interactive Plotly graphics, notification center, and manual overrides. | `app.py` | Intuitive farmer-friendly accessibility on mobile or desktop browsers. |
| **Edge Computing & TFLite** | Computation performed locally at the edge of the network rather than in centralized cloud servers. | Exported lightweight 2.72 MB TensorFlow Lite model (`mobilenetv2_turmeric.tflite`) for offline field deployment. | `models/mobilenetv2_turmeric.tflite` | Field resilience in remote rural farmland lacking cellular connectivity. |
| **Data Analytics & Reporting** | Algorithmic analysis of datasets to extract operational insights and regulatory records. | Automated confusion matrix analysis, time-series telemetry charts, and ReportLab PDF/CSV generation. | `src/reports.py`, `src/evaluate.py` | Auditable farm management records for organic certification and bank crop loans. |

---

## 3. The 8-Stage Cyber-Physical Feedback Loop

```
[1. Field Environment (Simulated Physical Layer)]
         │
         ▼
[2. ESP32 Sensor Nodes (Data Acquisition Layer)]
         │
         ▼
[3. Edge Gateway & SQLite Database (Data Persistence)]
         │
         ▼
[4. MobileNetV2 Vision & Diagnostics (Intelligence Layer)]
         │
         ▼
[5. Agronomic Rule & Advisory Engine (Decision Support)]
         │
         ▼
[6. Human-in-the-Loop / Auto Controller (Gating Layer)]
         │
         ▼
[7. Water Pump Actuator (Physical Feedback Layer)]
         │
         ▼
[8. Agricultural Digital Twin (Cyber Mirror & Sync)]
         │
         └──────────> [Continuous Field Monitoring] ───┘
```
