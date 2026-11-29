"""
TurmericSense - Cyber-Physical System (CPS) Coordinator
Industry 4.0 Synchronized Closed-Loop Architecture
"""

import os
import json
import plotly.graph_objects as go
from datetime import datetime
from src.database import (
    log_system_event,
    get_digital_twin_state,
    get_thresholds,
    add_notification
)

class CyberPhysicalSystemCoordinator:
    """
    Central CPS Orchestrator integrating:
    1. Agricultural Field (Simulated Physical Layer)
    2. Edge IoT Nodes (Sensing & Data Acquisition)
    3. AI Vision + Rule Engines (Intelligence Layer)
    4. Decision Support & HITL (Cognitive Layer)
    5. Actuation & Irrigation (Physical Feedback)
    6. Digital Twin (Virtual Mirror & Bi-Directional Sync)
    """
    
    CPS_STAGES = [
        {"step": 1, "id": "FIELD_SIM", "name": "Field Environment", "module": "src/iot_simulation.py", "type": "Physical Layer (Simulated)"},
        {"step": 2, "id": "IOT_NODES", "name": "ESP32 Sensor Nodes", "module": "src/iot_simulation.py", "type": "Data Acquisition"},
        {"step": 3, "id": "EDGE_GATEWAY", "name": "Edge Telemetry & SQLite", "module": "src/database.py", "type": "Data Storage & Bus"},
        {"step": 4, "id": "AI_VISION", "name": "MobileNetV2 Diagnostics", "module": "src/predict.py", "type": "Computer Vision / AI"},
        {"step": 5, "id": "DECISION_ENG", "name": "Rule & Advisory Engine", "module": "src/hitl.py", "type": "Decision Support"},
        {"step": 6, "id": "CONTROL_HITL", "name": "HITL / Auto Control", "module": "src/hitl.py", "type": "Human-Machine Interface"},
        {"step": 7, "id": "ACTUATOR_PUMP", "name": "Irrigation Actuator", "module": "src/irrigation.py", "type": "Physical Feedback"},
        {"step": 8, "id": "DIGITAL_TWIN", "name": "Digital Twin Sync", "module": "src/digital_twin.py", "type": "Cyber Synchronization"}
    ]
    
    INDUSTRY_40_CONCEPTS = [
        {
            "concept": "Artificial Intelligence (AI)",
            "definition": "The simulation of human intelligence in machines programmed to think and learn.",
            "implementation": "Transfer-learned MobileNetV2 classifying 5 diagnostic categories of turmeric leaf and rhizome conditions with 97.50% test accuracy.",
            "module": "src/model.py & src/predict.py",
            "inputs": "224x224 RGB Turmeric leaf/rhizome imagery",
            "processing": "Convolutional feature extraction, depthwise separable conv, softmax classification",
            "outputs": "Disease classification, softmax probabilities, organ verification",
            "benefits": "Early pathogen detection, preventing epidemic crop loss without destructive rhizome sampling"
        },
        {
            "concept": "Deep Learning & Computer Vision",
            "definition": "Multi-layered neural architectures capable of extracting high-level semantic visual features.",
            "implementation": "2-stage fine-tuned MobileNetV2 with inverted residual bottlenecks and Adam optimization.",
            "module": "src/model.py & src/train.py",
            "inputs": "Holdout test set of 160 clean images",
            "processing": "Hierarchical edge, texture, and lesion pattern recognition",
            "outputs": "Categorical prediction, per-class F1-scores (100% on Taphrina Leaf Blotch)",
            "benefits": "Automated visual inspection matching or exceeding expert human agronomist precision"
        },
        {
            "concept": "Internet of Things (IoT)",
            "definition": "Network of interconnected physical computing devices and sensors streaming telemetry over communications protocols.",
            "implementation": "Simulated multi-node ESP32 edge deployment with SHT31 temperature/humidity and capacitive soil moisture sensors streaming periodic JSON payloads.",
            "module": "src/iot_simulation.py",
            "inputs": "Microclimate physical phenomena (soil moisture tension, ambient humidity, temperature)",
            "processing": "Analog-to-digital conversion, telemetry serialization, packet transmission",
            "outputs": "Timestamped telemetry logs stored in SQLite",
            "benefits": "Continuous real-time field monitoring eliminating manual soil sampling"
        },
        {
            "concept": "Cyber-Physical Systems (CPS)",
            "definition": "Engineered systems that integrate computational algorithms with physical processes via a seamless closed feedback loop.",
            "implementation": "Sensors collect soil data -> AI/rules compute water deficit -> Actuators adjust soil moisture -> Digital Twin updates.",
            "module": "src/cps_architecture.py",
            "inputs": "Soil moisture sensors, crop health cameras",
            "processing": "Closed-loop feedback control with hysteresis and safety cutoffs",
            "outputs": "Physical pump actuation affecting soil moisture in the field",
            "benefits": "Self-regulating precision agriculture with minimal water waste"
        },
        {
            "concept": "Digital Twin",
            "definition": "A dynamic digital mirror of a physical asset, process, or system that continuously updates from real-time data.",
            "implementation": "Virtual 2D spatial and 3D topographical model representing Zones A, B, and C with synchronized health index, sensor states, and pump status.",
            "module": "src/digital_twin.py",
            "inputs": "Live sensor telemetry, latest MobileNetV2 crop diagnoses, pump states",
            "processing": "State synchronization, composite health indexing, 2D/3D Plotly rendering",
            "outputs": "Interactive visual twin with green/yellow/red risk telemetry",
            "benefits": "Remote situational awareness and predictive field scouting"
        },
        {
            "concept": "Smart Automation & Feedback Control",
            "definition": "Automated execution of actions based on sensory feedback without constant manual intervention.",
            "implementation": "Automated pump start (< 45% moisture) and stop (>= 70% moisture) with hysteresis, water accounting, and emergency overrides.",
            "module": "src/irrigation.py",
            "inputs": "Soil moisture percentage, runtime timer",
            "processing": "Dual-threshold hysteresis control loop with max runtime safety",
            "outputs": "Relay ON/OFF control signal, water liters calculated",
            "benefits": "Optimal water conservation, eliminates crop water stress and root drowning"
        },
        {
            "concept": "Human-in-the-Loop (HITL)",
            "definition": "A governance model integrating human oversight into autonomous workflows to ensure safety, trust, and accountability.",
            "implementation": "Semi-autonomous mode where the system drafts irrigation/spray recommendations, but waits for explicit farmer approval before actuation.",
            "module": "src/hitl.py",
            "inputs": "Sensor alerts, disease predictions",
            "processing": "Reasoning generation, audit logging, approval/rejection decision gating",
            "outputs": "Authorized pump start or logged rejection trail",
            "benefits": "Combines AI computational power with farmer agronomic expertise"
        },
        {
            "concept": "Human-Machine Interface (HMI)",
            "definition": "User interface connecting an operator to a controller, cyber-physical system, or automation equipment.",
            "implementation": "Multi-page interactive Streamlit dashboard featuring responsive metrics, Plotly graphics, notification center, and manual controls.",
            "module": "app.py",
            "inputs": "User clicks, camera uploads, filter selections",
            "processing": "Streamlit reactive session state and Plotly rendering",
            "outputs": "Visual dashboards, downloadable reports, interactive control panels",
            "benefits": "Intuitive farmer-friendly accessibility on mobile or desktop browsers"
        },
        {
            "concept": "Edge Computing & TFLite",
            "definition": "Computation performed close to the source of data generation rather than relying solely on centralized cloud servers.",
            "implementation": "Optimized 2.72 MB TensorFlow Lite model (mobilenetv2_turmeric.tflite) capable of offline edge inference on low-power devices.",
            "module": "models/mobilenetv2_turmeric.tflite",
            "inputs": "Quantized/compressed float32 image tensors",
            "processing": "TFLite interpreter edge execution",
            "outputs": "Low-latency classification predictions without internet connectivity",
            "benefits": "Field resilience in rural agricultural zones with poor network connectivity"
        },
        {
            "concept": "Data Analytics & Reporting",
            "definition": "Analysis of raw data to discover meaningful patterns, draw conclusions, and support business/field decisions.",
            "implementation": "Automated confusion matrix analysis, time-series telemetry charts, and ReportLab PDF / CSV export.",
            "module": "src/reports.py & src/evaluate.py",
            "inputs": "Historical observations, sensor logs, evaluation test metrics",
            "processing": "Statistical aggregation, precision/recall computation, PDF styling",
            "outputs": "Auditable field inspection PDFs and CSV data exports",
            "benefits": "Data-driven farm record-keeping and agricultural certification compliance"
        }
    ]

    def __init__(self, db_path=None):
        self.db_path = db_path

    def run_cycle(self, iot_engine, irrigation_controller, hitl_system, digital_twin):
        """
        Executes one full iteration of the synchronized Cyber-Physical feedback loop.
        """
        # 1. Step Telemetry Simulation
        readings = iot_engine.step_simulation(
            active_pumps={z: (p["status"] == "ON") for z, p in irrigation_controller.pumps.items()}
        )
        
        # 2. Advance active pump durations and water usage
        irrigation_controller.increment_pump_duration(seconds=5)
        
        # 3. Closed-Loop Evaluation per Zone
        for node_id, data in iot_engine.node_telemetry.items():
            zone = data["zone"]
            moist = data["soil_moisture"]
            status = data["status"]
            
            # Evaluate irrigation rule
            irrigation_controller.evaluate_zone_rules(
                zone_name=zone,
                current_moisture=moist,
                sensor_status=status
            )
            
        # 4. Generate HITL proposals if thresholds breached
        hitl_system.analyze_field_for_proposals(iot_engine.node_telemetry)
        
        # 5. Synchronize Digital Twin
        digital_twin.sync_from_telemetry(
            iot_engine.node_telemetry,
            active_pumps={z: (p["status"] == "ON") for z, p in irrigation_controller.pumps.items()}
        )
        
        return {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "nodes_active": sum(1 for n in iot_engine.node_telemetry.values() if n["status"] == "ONLINE"),
            "pumps_running": sum(1 for p in irrigation_controller.pumps.values() if p["status"] == "ON")
        }

    def render_architecture_diagram(self):
        """
        Renders an interactive Cyber-Physical System data-flow diagram in Plotly.
        """
        stages = self.CPS_STAGES
        x_coords = [1, 2.5, 4, 5.5, 7, 8.5, 7, 5]
        y_coords = [2, 3.5, 3.5, 3.5, 3.5, 2, 0.5, 0.5]
        names = [f"<b>Step {s['step']}: {s['name']}</b><br><i>{s['type']}</i>" for s in stages]
        colors = ["#4caf50", "#2196f3", "#9c27b0", "#ff9800", "#e91e63", "#00bcd4", "#3f51b5", "#009688"]

        fig = go.Figure()

        # Connective arrows (Closed Feedback Loop)
        for i in range(len(stages)):
            next_i = (i + 1) % len(stages)
            fig.add_annotation(
                x=x_coords[next_i], y=y_coords[next_i],
                ax=x_coords[i], ay=y_coords[i],
                xref="x", yref="y", axref="x", ayref="y",
                showarrow=True,
                arrowhead=2,
                arrowsize=1.2,
                arrowwidth=2,
                arrowcolor="#616161"
            )

        # Nodes
        fig.add_trace(go.Scatter(
            x=x_coords, y=y_coords,
            mode="markers+text",
            marker=dict(size=42, color=colors, line=dict(color="#ffffff", width=2)),
            text=[f"<b>{s['step']}</b>" for s in stages],
            textfont=dict(color="#ffffff", size=14),
            hoverinfo="text",
            hovertext=[f"<b>{s['name']}</b><br>Layer: {s['type']}<br>Code: {s['module']}" for s in stages]
        ))

        # Node labels below markers
        for i, (x, y, s) in enumerate(zip(x_coords, y_coords, stages)):
            offset_y = 0.4 if y > 1.5 else -0.4
            fig.add_annotation(
                x=x, y=y + offset_y,
                text=f"<b>{s['name']}</b><br><span style='font-size:10px; color:#555;'>{s['module']}</span>",
                showarrow=False,
                font=dict(size=11, color="#212121"),
                bgcolor="rgba(255,255,255,0.85)",
                bordercolor=colors[i],
                borderwidth=1
            )

        fig.update_layout(
            title="<b>Cyber-Physical System (CPS): Closed-Loop Feedback Flow</b>",
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[0, 9.5]),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-0.5, 4.5]),
            height=420,
            margin=dict(l=20, r=20, t=50, b=20),
            plot_bgcolor="#f1f8e9"
        )
        return fig
