"""
TurmericSense - AI-Based Turmeric Disease Detection & Industry 4.0 Field Monitoring
Full-Stack Cyber-Physical System Dashboard
"""

import os
import sys

# Ensure project root is in sys.path and KERAS_HOME points inside workspace
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
os.environ.setdefault("KERAS_HOME", os.path.join(PROJECT_ROOT, ".keras"))

import json
import sqlite3
import pandas as pd
import numpy as np
from datetime import datetime
from PIL import Image

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

# Local application modules
from src.database import (
    init_db,
    get_observations,
    save_observation,
    get_thresholds,
    update_thresholds,
    get_sensor_logs,
    save_sensor_reading,
    get_zones,
    get_sensor_nodes,
    update_sensor_node_status,
    get_digital_twin_state,
    update_digital_twin_state,
    get_irrigation_history,
    log_irrigation_action,
    get_human_approvals,
    create_human_approval,
    decide_human_approval,
    get_notifications,
    add_notification,
    mark_notification_read,
    get_system_event_logs,
    DB_PATH
)
from src.predict import (
    TurmericPredictor,
    validate_image_input,
    get_verified_evaluation_metrics,
    FIELD_ADVISORIES
)
from src.reports import (
    generate_csv_report,
    generate_telemetry_csv,
    generate_irrigation_csv,
    generate_pdf_report
)
from src.iot_simulation import IoTSimulationEngine
from src.irrigation import SmartIrrigationController
from src.hitl import HITLDecisionSupport
from src.digital_twin import AgriculturalDigitalTwin
from src.cps_architecture import CyberPhysicalSystemCoordinator

# Initialize database schema and initial records
init_db()

# Streamlit Page Configuration
st.set_page_config(
    page_title="TurmericSense - Industry 4.0 Smart Agriculture",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Industry 4.0 Farmer-Friendly Agronomic Aesthetic
st.markdown("""
<style>
    :root {
        --primary: #1b5e20;
        --secondary: #2e7d32;
        --accent: #f57f17;
        --background: #f9fbe7;
    }
    .main-header {
        font-size: 2.1rem;
        font-weight: 800;
        color: #1b5e20;
        margin-bottom: 0.1rem;
    }
    .sub-header {
        font-size: 1.0rem;
        color: #424242;
        margin-bottom: 1.2rem;
    }
    .metric-card {
        background: #ffffff;
        border: 1px solid #e0e0e0;
        border-radius: 8px;
        padding: 0.9rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.03);
        margin-bottom: 0.8rem;
        border-left: 5px solid #2e7d32;
    }
    .metric-title {
        font-size: 0.8rem;
        text-transform: uppercase;
        color: #616161;
        font-weight: 600;
    }
    .metric-val {
        font-size: 1.55rem;
        font-weight: 700;
        color: #1b5e20;
        margin-top: 0.1rem;
    }
    .alert-banner {
        background-color: #fff3e0;
        border-left: 5px solid #ff9800;
        padding: 0.8rem;
        border-radius: 6px;
        margin-bottom: 0.8rem;
        font-size: 0.9rem;
    }
    .success-banner {
        background-color: #e8f5e9;
        border-left: 5px solid #4caf50;
        padding: 0.8rem;
        border-radius: 6px;
        margin-bottom: 0.8rem;
        font-size: 0.9rem;
    }
    .info-banner {
        background-color: #e1f5fe;
        border-left: 5px solid #03a9f4;
        padding: 0.8rem;
        border-radius: 6px;
        margin-bottom: 0.8rem;
        font-size: 0.9rem;
    }
    .critical-banner {
        background-color: #ffebee;
        border-left: 5px solid #e53935;
        padding: 0.8rem;
        border-radius: 6px;
        margin-bottom: 0.8rem;
        font-size: 0.9rem;
    }
    .stButton>button {
        border-radius: 6px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# Singleton System Orchestrator (Session State Persistence)
# ---------------------------------------------------------
if "iot_engine" not in st.session_state:
    st.session_state.iot_engine = IoTSimulationEngine(db_path=DB_PATH)
if "irrig_controller" not in st.session_state:
    st.session_state.irrig_controller = SmartIrrigationController(db_path=DB_PATH)
if "hitl_system" not in st.session_state:
    st.session_state.hitl_system = HITLDecisionSupport(db_path=DB_PATH)
if "digital_twin" not in st.session_state:
    st.session_state.digital_twin = AgriculturalDigitalTwin(db_path=DB_PATH)
if "cps_coord" not in st.session_state:
    st.session_state.cps_coord = CyberPhysicalSystemCoordinator(db_path=DB_PATH)

iot_engine = st.session_state.iot_engine
irrig_controller = st.session_state.irrig_controller
hitl_system = st.session_state.hitl_system
digital_twin = st.session_state.digital_twin
cps_coord = st.session_state.cps_coord

# Cached AI Predictor
@st.cache_resource(show_spinner="Loading TurmericSense MobileNetV2 Model...")
def load_cached_predictor():
    model_path = os.path.join(PROJECT_ROOT, "models", "best_mobilenetv2.keras")
    return TurmericPredictor(model_path=model_path)

try:
    predictor = load_cached_predictor()
except Exception as e:
    predictor = None

# Handle Navigation Redirects
if "nav_redirect" in st.session_state:
    st.session_state["nav_choice"] = st.session_state.pop("nav_redirect")

# ---------------------------------------------------------
# Sidebar Navigation (12 Industry 4.0 Pages)
# ---------------------------------------------------------
st.sidebar.markdown("<h2 style='color:#1b5e20; margin-top:0;'>🌱 TurmericSense</h2>", unsafe_allow_html=True)
st.sidebar.caption("Industry 4.0 AI Diagnostics & CPS Field Monitoring")

NAV_PAGES = [
    "🏠 Home Dashboard",
    "🔍 AI Disease Detection",
    "🌐 Digital Twin",
    "🗺️ Field Monitoring",
    "📡 IoT Sensor Monitoring",
    "💧 Smart Irrigation & Automation",
    "🤝 Human-in-the-Loop Control",
    "📜 Field History",
    "📊 Model Performance",
    "📑 Reports & Export",
    "🏭 Industry 4.0 Architecture",
    "⚙️ Settings & Demonstration Scenarios"
]

default_index = 0
if "nav_choice" in st.session_state and st.session_state["nav_choice"] in NAV_PAGES:
    default_index = NAV_PAGES.index(st.session_state["nav_choice"])

nav_choice = st.sidebar.radio("Navigation Menu", NAV_PAGES, index=default_index, key="nav_radio")
st.session_state["nav_choice"] = nav_choice

# Live CPS Quick Stepper on Sidebar
st.sidebar.markdown("---")
st.sidebar.markdown("### ⚡ CPS Closed-Loop Engine")
c1, c2 = st.sidebar.columns(2)
with c1:
    if st.button("▶️ Step Cycle", use_container_width=True, help="Advance IoT telemetry and feedback loop by 1 step"):
        res = cps_coord.run_cycle(iot_engine, irrig_controller, hitl_system, digital_twin)
        st.sidebar.success(f"Cycle @ {res['timestamp'][-8:]}")
        st.rerun()
with c2:
    if st.button("🛑 All Stop", use_container_width=True, help="Emergency halt all pumps"):
        irrig_controller.emergency_stop_all(operator="Sidebar Fast Stop")
        st.sidebar.warning("Pumps Halted")
        st.rerun()

# Unread Alerts Counter
unread_notifs = get_notifications(limit=5, unread_only=True)
if unread_notifs:
    st.sidebar.warning(f"🔔 **{len(unread_notifs)} Unread Alert(s)**")
    for n in unread_notifs[:2]:
        st.sidebar.caption(f"• **{n['title']}**: {n['message'][:65]}...")

st.sidebar.markdown("---")
st.sidebar.caption("B.Tech Industry 4.0 Individual Project | Apple Silicon Optimized")

# =========================================================
# PAGE 1: HOME DASHBOARD
# =========================================================
if nav_choice == "🏠 Home Dashboard":
    st.markdown("<div class='main-header'>🌱 TurmericSense: Industry 4.0 Smart Agriculture Platform</div>", unsafe_allow_html=True)
    st.markdown("<div class='sub-header'>Cyber-Physical Field Monitoring, MobileNetV2 Deep Learning Diagnostics & Digital Twin Simulation for <i>Curcuma longa</i></div>", unsafe_allow_html=True)
    
    # Live KPI Row
    obs_all = get_observations()
    total_obs = len(obs_all)
    dt_states = digital_twin.get_synchronized_state()
    avg_health_idx = np.mean([s["health_index"] for s in dt_states]) if dt_states else 90.0
    active_nodes = sum(1 for n in iot_engine.node_telemetry.values() if n["status"] == "ONLINE")
    active_pumps = sum(1 for p in irrig_controller.pumps.values() if p["status"] == "ON")
    pending_approvals = len(get_human_approvals(status="PENDING"))
    verified_metrics = get_verified_evaluation_metrics()
    
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-title'>Overall Field Health</div>
            <div class='metric-val'>{avg_health_idx:.1f}%</div>
        </div>
        """, unsafe_allow_html=True)
    with k2:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-title'>Active IoT Nodes</div>
            <div class='metric-val'>{active_nodes} / 3 Nodes</div>
        </div>
        """, unsafe_allow_html=True)
    with k3:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-title'>Pending HITL Approvals</div>
            <div class='metric-val'>{pending_approvals} Tasks</div>
        </div>
        """, unsafe_allow_html=True)
    with k4:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-title'>Verified Test Accuracy</div>
            <div class='metric-val'>{verified_metrics['overall_accuracy']*100:.2f}%</div>
        </div>
        """, unsafe_allow_html=True)

    k5, k6, k7, k8 = st.columns(4)
    with k5:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-title'>Scouted Observations</div>
            <div class='metric-val'>{total_obs} Images</div>
        </div>
        """, unsafe_allow_html=True)
    with k6:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-title'>Active Water Pumps</div>
            <div class='metric-val'>{active_pumps} Running</div>
        </div>
        """, unsafe_allow_html=True)
    with k7:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-title'>TFLite Model Size</div>
            <div class='metric-val'>2.72 MB</div>
        </div>
        """, unsafe_allow_html=True)
    with k8:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-title'>Edge Device State</div>
            <div class='metric-val'>M1 / TFLite Edge</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # Zone-Wise Real-Time Digital Twin Summary Cards
    st.subheader("🌾 Agricultural Field Zones (Digital Twin Synchronized)")
    z_col1, z_col2, z_col3 = st.columns(3)
    cols = [z_col1, z_col2, z_col3]
    
    for i, state in enumerate(dt_states):
        with cols[i]:
            risk = state["disease_risk"]
            border_color = "#2e7d32" if risk == "LOW" else ("#ff9800" if risk == "MEDIUM" else "#d32f2f")
            badge = "🟢 NORMAL" if risk == "LOW" else ("🟡 WARNING" if risk == "MEDIUM" else "🔴 CRITICAL")
            
            st.markdown(f"""
            <div style='background:#ffffff; border:1px solid #e0e0e0; border-top:4px solid {border_color}; border-radius:8px; padding:12px; margin-bottom:10px;'>
                <div style='display:flex; justify-content:space-between; align-items:center;'>
                    <h4 style='margin:0; color:#1b5e20;'>{state['zone_name']}</h4>
                    <span style='font-size:11px; font-weight:700; color:{border_color};'>{badge}</span>
                </div>
                <div style='font-size:12px; color:#555; margin-top:4px;'>Condition: <b>{state['crop_health']}</b></div>
                <hr style='margin:8px 0;'>
                <div style='font-size:12px;'>
                    🌡️ Temp: <b>{state['temperature']}°C</b> &nbsp;|&nbsp; 💧 Humidity: <b>{state['humidity']}%</b><br>
                    🌱 Soil Moisture: <b>{state['soil_moisture']}%</b> &nbsp;|&nbsp; 🚿 Pump: <b>{state['pump_status']}</b><br>
                    🔍 Latest AI Diagnosis: <b>{state['latest_prediction']}</b> ({state['latest_confidence']*100:.1f}%)
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")
    
    # System Workflow & Quick Action Panels
    left_c, right_c = st.columns([3, 2])
    with left_c:
        st.subheader("⚙️ Industry 4.0 Cyber-Physical System Workflow")
        st.markdown("""
        TurmericSense integrates sensing, cognition, decision-making, and physical actuation:
        
        * **1. Physical / Simulated Layer:** 3 agricultural zones monitored by ESP32 edge sensor nodes.
        * **2. AI Vision Diagnostics:** MobileNetV2 with dedicated **Leaf-Focused Field Triage** validating organ features.
        * **3. Closed-Loop Automation:** Dual-threshold hysteresis automatically regulates drip irrigation.
        * **4. Human-in-the-Loop (HITL):** Semi-autonomous decision support requiring agronomist authorization for high-impact actions.
        * **5. Virtual Digital Twin:** Real-time bi-directional synchronization with SQLite persistence.
        """)
        
        st.markdown("#### 🚀 Quick Action Shortcuts")
        q1, q2, q3 = st.columns(3)
        with q1:
            if st.button("🔍 Diagnose Leaf Photo", use_container_width=True):
                st.session_state["nav_redirect"] = "🔍 AI Disease Detection"
                st.rerun()
        with q2:
            if st.button("🌐 Open Digital Twin", use_container_width=True):
                st.session_state["nav_redirect"] = "🌐 Digital Twin"
                st.rerun()
        with q3:
            if st.button("🤝 Review HITL Tasks", use_container_width=True):
                st.session_state["nav_redirect"] = "🤝 Human-in-the-Loop Control"
                st.rerun()

    with right_c:
        st.subheader("🔔 Recent System Events & Alerts")
        recent_events = get_system_event_logs(limit=6)
        if recent_events:
            for ev in recent_events:
                st.markdown(f"• **{ev['timestamp'][-8:]}** `[{ev['module']}]` {ev['event_type']} - {ev['details'][:55]}")
        else:
            st.info("No system events logged yet.")
            
        st.markdown("#### 📚 Diagnostic Reference")
        with st.expander("Diagnostic Encyclopedia"):
            st.markdown("""
            * **Healthy Leaf:** Intact canopy venation, high chlorophyll.
            * **Leaf Blotch (*Taphrina maculans*):** Oblong necrotic lesions.
            * **Dry Leaf:** Drought stress, water deficit, scorch margins.
            * **Rhizome Disease Root (*Pythium*):** Soft rot in subterranean root.
            * **Rhizome Healthy Root:** Firm, intact underground rhizomes.
            """)

# =========================================================
# PAGE 2: AI DISEASE DETECTION
# =========================================================
elif nav_choice == "🔍 AI Disease Detection":
    st.markdown("<div class='main-header'>🔍 AI Turmeric Disease Detection & Leaf Triage</div>", unsafe_allow_html=True)
    st.markdown("<div class='sub-header'>MobileNetV2 Deep Learning Classification with Organ Validation and Agronomic Advisories</div>", unsafe_allow_html=True)
    
    col_input, col_result = st.columns([1, 1])
    
    with col_input:
        st.subheader("1. Select or Upload Leaf Photo")
        leaf_only = st.checkbox("🌿 Enable Leaf-Focused Field Triage (Recommended for Standing Crops)", value=True,
                                help="Enforces foliage organ verification and re-normalizes over foliage classes to eliminate destructive root confusion.")
        
        input_method = st.radio("Choose Input Method", ["📁 Upload Custom Photo", "🖼️ Use Sample Test Gallery"], horizontal=True)
        
        image_to_process = None
        selected_sample_name = ""
        
        if input_method == "📁 Upload Custom Photo":
            uploaded_file = st.file_uploader("Upload Turmeric Crop Image", type=["jpg", "jpeg", "png", "webp"])
            if uploaded_file is not None:
                is_valid, err_msg, pil_img = validate_image_input(uploaded_file)
                if is_valid:
                    image_to_process = uploaded_file
                    st.image(pil_img, caption=f"Uploaded: {uploaded_file.name}", use_container_width=True)
                else:
                    st.error(f"Image Validation Error: {err_msg}")
        else:
            st.markdown("Select a verified dataset sample:")
            sample_options = {
                "Healthy Leaf Sample": "dataset/Healthy Leaf/Healthy Leaf00001.JPG",
                "Leaf Blotch (Taphrina) Sample": "dataset/Leaf Blotch/Leaf Blotch00001.JPG",
                "Dry Leaf (Moisture Deficit) Sample": "dataset/Dry Leaf/Dry Leaf00001.JPG",
                "Rhizome Disease Root Sample": "dataset/Rhizome Disease Root/Rhizome Disease Root00001.JPG",
                "Rhizome Healthy Root Sample": "dataset/Rhizome Healthy Root/Rhizome Healthy Root00001.JPG"
            }
            sample_choice = st.selectbox("Sample Gallery", list(sample_options.keys()))
            rel_path = sample_options[sample_choice]
            full_path = os.path.join(PROJECT_ROOT, rel_path)
            
            if os.path.exists(full_path):
                image_to_process = full_path
                selected_sample_name = sample_choice
                st.image(full_path, caption=f"Selected: {sample_choice}", use_container_width=True)
            else:
                st.warning(f"Sample file not found at: {rel_path}")

    with col_result:
        st.subheader("2. Diagnostic Intelligence Output")
        
        if image_to_process is not None and predictor is not None:
            with st.spinner("Executing MobileNetV2 Neural Inference..."):
                try:
                    res = predictor.predict(image_to_process, leaf_only_mode=leaf_only)
                    
                    pred_class = res["top_prediction"]
                    confidence = res["confidence"]
                    advisory = res["advisory"]
                    
                    # Display primary diagnostic badge
                    badge_color = "#2e7d32" if "Healthy" in pred_class else ("#ff9800" if "Dry" in pred_class else "#d32f2f")
                    st.markdown(f"""
                    <div style='background:#ffffff; border:1px solid #e0e0e0; border-left:6px solid {badge_color}; border-radius:8px; padding:15px; margin-bottom:15px;'>
                        <div style='font-size:12px; text-transform:uppercase; color:#616161; font-weight:600;'>Primary AI Diagnosis</div>
                        <div style='font-size:24px; font-weight:800; color:{badge_color}; margin:4px 0;'>{pred_class}</div>
                        <div style='font-size:14px; color:#424242;'>Confidence Score: <b>{confidence*100:.2f}%</b> &nbsp;|&nbsp; Organ: <b>{res['organ']}</b></div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Leaf Triage Section
                    if leaf_only:
                        lw = res["leaf_workflow"]
                        st.markdown("#### 🌿 Foliage Organ Verification")
                        f_col1, f_col2 = st.columns(2)
                        with f_col1:
                            st.metric("Foliage Feature Mass", f"{lw['leaf_mass']*100:.1f}%")
                        with f_col2:
                            st.metric("Root / Soil Pattern Mass", f"{lw['rhizome_mass']*100:.1f}%")
                            
                        if not lw["is_reliable"]:
                            for w in lw["warnings"]:
                                st.warning(f"⚠️ {w}")
                        else:
                            st.success("✅ Clean foliage organ verification passed. Low soil background interference.")
                            
                        st.markdown(f"**Field Triage Recommendation:** `{lw['top_leaf_class']}` ({lw['conditioned_confidence']*100:.1f}%)")
                    
                    # Probabilities Bar Chart
                    st.markdown("#### Prediction Probabilities Distribution")
                    probs = res["all_probabilities"]
                    prob_df = pd.DataFrame({"Class": list(probs.keys()), "Probability": list(probs.values())})
                    fig_p = px.bar(prob_df, x="Probability", y="Class", orientation="h",
                                   color="Probability", color_continuous_scale="Greens", range_x=[0, 1])
                    fig_p.update_layout(height=220, margin=dict(l=10, r=10, t=10, b=10))
                    st.plotly_chart(fig_p, use_container_width=True)
                    
                    # Actionable Advisory
                    st.markdown(f"""
                    <div class='info-banner'>
                        <b>Agronomic Advisory:</b><br>{advisory.get('advisory', 'No specific advisory available.')}
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # 1-Click Logging to SQLite
                    st.markdown("---")
                    st.markdown("#### 📝 Log Observation to Field Database")
                    l_col1, l_col2 = st.columns(2)
                    with l_col1:
                        target_zone = st.selectbox("Assign to Field Zone", ["Zone A (North Ridge)", "Zone B (Center Canal)", "Zone C (South Terrace)"])
                    with l_col2:
                        obs_notes = st.text_input("Agronomist Field Notes", value=f"Scouted via web dashboard. Sample: {selected_sample_name or 'Uploaded'}")
                        
                    if st.button("💾 Save Observation to Database", use_container_width=True):
                        # Fetch current telemetry for environmental tagging
                        node_map = {"Zone A (North Ridge)": "ESP32-NODE-01", "Zone B (Center Canal)": "ESP32-NODE-02", "Zone C (South Terrace)": "ESP32-NODE-03"}
                        node_data = iot_engine.node_telemetry.get(node_map.get(target_zone, "ESP32-NODE-01"), {})
                        
                        obs_payload = {
                            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                            "zone": target_zone,
                            "image_filename": getattr(image_to_process, "name", "sample_photo.jpg") if hasattr(image_to_process, "name") else os.path.basename(str(image_to_process)),
                            "image_path": str(image_to_process) if isinstance(image_to_process, str) else "uploaded_file",
                            "prediction": pred_class,
                            "confidence": float(confidence),
                            "is_leaf_focused": leaf_only,
                            "foliage_mass": float(res["organ_masses"]["Leaf"]),
                            "rhizome_mass": float(res["organ_masses"]["Rhizome"]),
                            "all_probabilities": probs,
                            "severity": advisory.get("severity", "Unknown"),
                            "status": advisory.get("status", "Diagnosed"),
                            "advisory": advisory.get("advisory", ""),
                            "notes": obs_notes,
                            "sensor_temperature": node_data.get("temperature", 28.0),
                            "sensor_humidity": node_data.get("humidity", 70.0),
                            "sensor_soil_moisture": node_data.get("soil_moisture", 65.0)
                        }
                        obs_id = save_observation(obs_payload, db_path=DB_PATH)
                        st.success(f"Observation logged successfully as Record #{obs_id} in {target_zone}!")
                        st.rerun()

                except Exception as ex:
                    st.error(f"Inference Failure: {ex}")
        else:
            st.info("👈 Upload an image or select a sample from the left panel to execute diagnosis.")

# =========================================================
# PAGE 3: DIGITAL TWIN
# =========================================================
elif nav_choice == "🌐 Digital Twin":
    st.markdown("<div class='main-header'>🌐 Agricultural Digital Twin: Virtual Field Mirror</div>", unsafe_allow_html=True)
    st.markdown("<div class='sub-header'>Bi-Directional Cyber-Physical Synchronization Across Zones A, B, and C</div>", unsafe_allow_html=True)
    
    st.markdown("""
    <div class='info-banner'>
        <b>Industry 4.0 Digital Twin Prototype Notice:</b> This virtual model dynamically mirrors field microclimates,
        soil moisture dynamics, crop disease predictions, and actuator (pump) states stored in the SQLite database.
    </div>
    """, unsafe_allow_html=True)

    dt_states = digital_twin.get_synchronized_state()
    
    # Visualization Mode Selector (2D vs 3D)
    tab_2d, tab_3d = st.tabs(["🗺️ 2D Interactive Spatial Model", "🏔️ 3D Topographical Microclimate Model"])
    
    with tab_2d:
        fig_2d = digital_twin.create_interactive_2d_map()
        st.plotly_chart(fig_2d, use_container_width=True)
        
    with tab_3d:
        fig_3d = digital_twin.create_interactive_3d_terrain()
        st.plotly_chart(fig_3d, use_container_width=True)
        
    st.markdown("---")
    
    # Detailed Zone State Telemetry
    st.subheader("📊 Synchronized Zone States")
    dt_df = pd.DataFrame(dt_states)
    display_cols = ["zone_name", "crop_health", "temperature", "humidity", "soil_moisture", "disease_risk", "pump_status", "health_index", "latest_prediction", "last_updated"]
    rename_dict = {
        "zone_name": "Zone",
        "crop_health": "Health Status",
        "temperature": "Temp (°C)",
        "humidity": "Humidity (%)",
        "soil_moisture": "Soil Moisture (%)",
        "disease_risk": "Disease Risk",
        "pump_status": "Pump Status",
        "health_index": "Health Index",
        "latest_prediction": "Latest AI Diagnosis",
        "last_updated": "Synchronized At"
    }
    st.dataframe(dt_df[display_cols].rename(columns=rename_dict), use_container_width=True)
    
    # Manual Sync Button
    if st.button("🔄 Force Bi-Directional State Synchronization", use_container_width=True):
        digital_twin.sync_from_telemetry(iot_engine.node_telemetry, active_pumps={z: (p["status"] == "ON") for z, p in irrig_controller.pumps.items()})
        st.success("Digital Twin state successfully synchronized with field database!")
        st.rerun()

# =========================================================
# PAGE 4: FIELD MONITORING
# =========================================================
elif nav_choice == "🗺️ Field Monitoring":
    st.markdown("<div class='main-header'>🗺️ Agricultural Field Monitoring & Spatial Analytics</div>", unsafe_allow_html=True)
    st.markdown("<div class='sub-header'>Zonal Agronomic Attributes, Risk Heatmaps, and Soil Classification</div>", unsafe_allow_html=True)
    
    zones = get_zones()
    z_df = pd.DataFrame(zones)
    st.subheader("Field Zone Attributes & Soil Profiles")
    st.dataframe(z_df, use_container_width=True)
    
    st.markdown("---")
    
    # Historical Observation Spatial Breakdown
    obs_all = get_observations()
    if obs_all:
        df_obs = pd.DataFrame(obs_all)
        c1, c2 = st.columns(2)
        with c1:
            st.subheader("Diagnosis Distribution by Zone")
            fig_z = px.histogram(df_obs, x="zone", color="prediction", barmode="group",
                                 color_discrete_sequence=px.colors.qualitative.Set2)
            fig_z.update_layout(height=320, margin=dict(l=10, r=10, t=10, b=10))
            st.plotly_chart(fig_z, use_container_width=True)
        with c2:
            st.subheader("Severity Breakdown Across Zones")
            fig_s = px.pie(df_obs, names="severity", color="severity",
                           color_discrete_map={"None (Healthy)": "#4caf50", "Moderate to High": "#ff9800", "High (Active Pathogen)": "#e53935"})
            fig_s.update_layout(height=320, margin=dict(l=10, r=10, t=10, b=10))
            st.plotly_chart(fig_s, use_container_width=True)

# =========================================================
# PAGE 5: IOT SENSOR MONITORING
# =========================================================
elif nav_choice == "📡 IoT Sensor Monitoring":
    st.markdown("<div class='main-header'>📡 IoT Telemetry & Edge Sensor Network</div>", unsafe_allow_html=True)
    st.markdown("<div class='sub-header'>ESP32 Multi-Node Microclimate Streams (Temperature, Humidity, Soil Moisture)</div>", unsafe_allow_html=True)
    
    # Simulation Control Banner
    sim_col1, sim_col2, sim_col3 = st.columns([2, 1, 1])
    with sim_col1:
        st.markdown("""
        <div class='info-banner'>
            <b>Edge IoT Hardware Simulation:</b> Monitoring 3 simulated ESP32 nodes streaming calibrated microclimate telemetry.
            All packets conform to standard Industry 4.0 MQTT / JSON payload specifications.
        </div>
        """, unsafe_allow_html=True)
    with sim_col2:
        interval = st.selectbox("Update Interval", ["2 Seconds", "5 Seconds", "10 Seconds"], index=1)
        iot_engine.update_interval_sec = int(interval.split(" ")[0])
    with sim_col3:
        if st.button("⚡ Step Telemetry Tick", use_container_width=True):
            iot_engine.step_simulation(active_pumps={z: (p["status"] == "ON") for z, p in irrig_controller.pumps.items()})
            st.rerun()

    # Telemetry Nodes Cards
    st.subheader("Node Telemetry Cards")
    n1, n2, n3 = st.columns(3)
    node_cols = [n1, n2, n3]
    
    for i, (node_id, data) in enumerate(iot_engine.node_telemetry.items()):
        with node_cols[i]:
            status_color = "#2e7d32" if data["status"] == "ONLINE" else "#d32f2f"
            st.markdown(f"""
            <div style='background:#ffffff; border:1px solid #e0e0e0; border-top:4px solid {status_color}; border-radius:8px; padding:12px; margin-bottom:10px;'>
                <div style='display:flex; justify-content:space-between; align-items:center;'>
                    <h4 style='margin:0; color:#1b5e20;'>{node_id}</h4>
                    <span style='font-size:11px; font-weight:700; color:{status_color};'>{data['status']}</span>
                </div>
                <div style='font-size:11px; color:#616161;'>{data['zone']}</div>
                <hr style='margin:8px 0;'>
                <div style='font-size:13px;'>
                    🌡️ Temperature: <b>{data['temperature']}°C</b><br>
                    💧 Humidity: <b>{data['humidity']}%</b><br>
                    🌱 Soil Moisture: <b>{data['soil_moisture']}%</b><br>
                    🔋 Battery Level: <b>{data['battery']}%</b>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Faculty Fault Injection Button
            if data["status"] == "ONLINE":
                if st.button(f"Disconnect {node_id}", key=f"disc_{node_id}"):
                    iot_engine.inject_node_fault(node_id, "DISCONNECT")
                    st.rerun()
            else:
                if st.button(f"Reconnect {node_id}", key=f"rec_{node_id}"):
                    iot_engine.inject_node_fault(node_id, "RECONNECT")
                    st.rerun()

    st.markdown("---")
    
    # Historical Telemetry Time-Series
    st.subheader("📈 Time-Series Telemetry Analysis")
    logs = get_sensor_logs(limit=150)
    if logs:
        df_logs = pd.DataFrame(logs)
        df_logs["timestamp"] = pd.to_datetime(df_logs["timestamp"])
        df_logs = df_logs.sort_values("timestamp")
        
        t_tab1, t_tab2, t_tab3 = st.tabs(["🌱 Soil Moisture Trends", "🌡️ Temperature Trends", "💧 Relative Humidity Trends"])
        with t_tab1:
            fig_m = px.line(df_logs, x="timestamp", y="soil_moisture", color="zone",
                            title="Volumetric Soil Moisture (%) vs Zones", markers=True)
            fig_m.add_hline(y=45.0, line_dash="dash", line_color="red", annotation_text="Lower Threshold (45%)")
            fig_m.add_hline(y=70.0, line_dash="dash", line_color="green", annotation_text="Target Moisture (70%)")
            st.plotly_chart(fig_m, use_container_width=True)
        with t_tab2:
            fig_t = px.line(df_logs, x="timestamp", y="temperature", color="zone",
                            title="Canopy Temperature (°C) vs Zones", markers=True)
            fig_t.add_hline(y=35.0, line_dash="dash", line_color="red", annotation_text="Thermal Alert (35°C)")
            st.plotly_chart(fig_t, use_container_width=True)
        with t_tab3:
            fig_h = px.line(df_logs, x="timestamp", y="humidity", color="zone",
                            title="Relative Humidity (%) vs Zones", markers=True)
            fig_h.add_hline(y=90.0, line_dash="dash", line_color="purple", annotation_text="Fungal Sporulation Alert (90%)")
            st.plotly_chart(fig_h, use_container_width=True)
            
    # Mock MQTT Packet Viewer
    st.markdown("---")
    st.subheader("📦 Industry 4.0 Edge MQTT Telemetry Payload")
    mqtt_packet = iot_engine.get_mock_mqtt_packet("ESP32-NODE-01")
    st.json(mqtt_packet)

# =========================================================
# PAGE 6: SMART IRRIGATION & AUTOMATION
# =========================================================
elif nav_choice == "💧 Smart Irrigation & Automation":
    st.markdown("<div class='main-header'>💧 Smart Irrigation & Actuator Automation</div>", unsafe_allow_html=True)
    st.markdown("<div class='sub-header'>Closed-Loop Feedback Control with Dual-Threshold Hysteresis and Water Accounting</div>", unsafe_allow_html=True)
    
    # Global Emergency Stop
    e1, e2 = st.columns([3, 1])
    with e1:
        st.markdown("""
        <div class='info-banner'>
            <b>Closed-Loop Irrigation Architecture:</b> Pumps automatically activate when soil moisture drops below <b>45%</b>,
            and halt once the target <b>70%</b> is restored. Protected against over-watering and dry-run relay failure.
        </div>
        """, unsafe_allow_html=True)
    with e2:
        if st.button("🚨 GLOBAL EMERGENCY STOP", use_container_width=True, type="primary"):
            irrig_controller.emergency_stop_all(operator="Web Dashboard Admin")
            st.error("Global Emergency Stop triggered! All active pumps halted immediately.")
            st.rerun()

    st.markdown("---")
    st.subheader("🚿 Zonal Water Pump Controllers")
    p1, p2, p3 = st.columns(3)
    pump_cols = [p1, p2, p3]
    
    for i, (zone_name, p_state) in enumerate(irrig_controller.pumps.items()):
        with pump_cols[i]:
            # Current soil moisture from IoT engine
            node_map = {"Zone A (North Ridge)": "ESP32-NODE-01", "Zone B (Center Canal)": "ESP32-NODE-02", "Zone C (South Terrace)": "ESP32-NODE-03"}
            c_moist = iot_engine.node_telemetry.get(node_map.get(zone_name), {}).get("soil_moisture", 60.0)
            
            p_color = "#00bcd4" if p_state["status"] == "ON" else "#757575"
            st.markdown(f"""
            <div style='background:#ffffff; border:1px solid #e0e0e0; border-top:4px solid {p_color}; border-radius:8px; padding:12px; margin-bottom:10px;'>
                <h4 style='margin:0; color:#1b5e20;'>{zone_name}</h4>
                <div style='font-size:12px; color:#555;'>Pump State: <b style='color:{p_color};'>{p_state['status']}</b></div>
                <hr style='margin:8px 0;'>
                <div style='font-size:12px;'>
                    🌱 Current Moisture: <b>{c_moist}%</b><br>
                    🎯 Target Moisture: <b>{p_state['target_moisture']}%</b><br>
                    ⏱️ Active Runtime: <b>{p_state['duration_seconds']}s</b><br>
                    💧 Water Dispensed: <b>{p_state['water_liters_total']:.1f} Liters</b>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Mode Selector
            new_mode = st.selectbox(f"Control Mode ({zone_name.split(' ')[0]})", ["AUTOMATIC", "MANUAL", "HUMAN_APPROVAL"],
                                    index=["AUTOMATIC", "MANUAL", "HUMAN_APPROVAL"].index(p_state["mode"]), key=f"mode_{zone_name}")
            p_state["mode"] = new_mode
            
            # Manual Controls
            b_start, b_stop = st.columns(2)
            with b_start:
                if st.button("Start Pump", key=f"start_{zone_name}", disabled=(p_state["status"] == "ON")):
                    irrig_controller.start_pump(zone_name, mode="MANUAL", soil_moisture=c_moist, notes="Manual user start")
                    st.rerun()
            with b_stop:
                if st.button("Stop Pump", key=f"stop_{zone_name}", disabled=(p_state["status"] == "OFF")):
                    irrig_controller.stop_pump(zone_name, soil_moisture=c_moist, reason="Manual user stop")
                    st.rerun()

    st.markdown("---")
    st.subheader("📜 Actuation & Water Accounting History")
    irrig_history = get_irrigation_history(limit=25)
    if irrig_history:
        st.dataframe(pd.DataFrame(irrig_history), use_container_width=True)
    else:
        st.info("No irrigation actions recorded yet.")

# =========================================================
# PAGE 7: HUMAN-IN-THE-LOOP CONTROL
# =========================================================
elif nav_choice == "🤝 Human-in-the-Loop Control":
    st.markdown("<div class='main-header'>🤝 Human-in-the-Loop (HITL) Decision Support</div>", unsafe_allow_html=True)
    st.markdown("<div class='sub-header'>Agronomic Governance, Farmer Oversight, and Semi-Autonomous Action Verification</div>", unsafe_allow_html=True)
    
    st.markdown("""
    <div class='info-banner'>
        <b>Industry 4.0 Human-in-the-Loop Architecture:</b> To guarantee safety and prevent catastrophic actuator misfires,
        critical recommendations (chemical fungicide sprays, major irrigation runs, drainage alterations) require explicit human agronomist validation.
    </div>
    """, unsafe_allow_html=True)
    
    pending_approvals = get_human_approvals(status="PENDING")
    
    st.subheader(f"📋 Pending Farmer Approvals ({len(pending_approvals)})")
    if pending_approvals:
        for app in pending_approvals:
            app_id = app["id"]
            zone = app["zone"]
            rec_type = app["recommendation_type"]
            rec_text = app["recommendation_text"]
            reason = app["reason"]
            
            st.markdown(f"""
            <div style='background:#ffffff; border:1px solid #ffb74d; border-left:6px solid #f57c00; border-radius:8px; padding:15px; margin-bottom:12px;'>
                <div style='display:flex; justify-content:space-between;'>
                    <h4 style='margin:0; color:#e65100;'>Proposal #{app_id}: {rec_type} ({zone})</h4>
                    <span style='font-size:11px; font-weight:700; color:#e65100;'>PENDING APPROVAL</span>
                </div>
                <div style='font-size:14px; font-weight:700; color:#212121; margin:6px 0;'>{rec_text}</div>
                <div style='font-size:12px; color:#555;'><b>Agronomic Reason:</b> {reason}</div>
            </div>
            """, unsafe_allow_html=True)
            
            b_app, b_rej = st.columns([1, 1])
            with b_app:
                if st.button(f"✅ Authorize & Execute #{app_id}", key=f"app_{app_id}", use_container_width=True):
                    ok, msg = hitl_system.execute_approval(app_id, irrigation_controller=irrig_controller, operator="Lead Agronomist")
                    if ok:
                        st.success(msg)
                    else:
                        st.error(msg)
                    st.rerun()
            with b_rej:
                if st.button(f"❌ Reject Recommendation #{app_id}", key=f"rej_{app_id}", use_container_width=True):
                    ok, msg = hitl_system.execute_rejection(app_id, operator="Lead Agronomist", reason="Farmer rejected proposal based on visual ground inspection.")
                    if ok:
                        st.warning(msg)
                    else:
                        st.error(msg)
                    st.rerun()
    else:
        st.success("✅ All agronomic recommendations have been reviewed. No pending tasks.")
        
    st.markdown("---")
    st.subheader("📜 HITL Decision Audit Trail")
    all_approvals = get_human_approvals(limit=50)
    if all_approvals:
        st.dataframe(pd.DataFrame(all_approvals), use_container_width=True)

# =========================================================
# PAGE 8: FIELD HISTORY
# =========================================================
elif nav_choice == "📜 Field History":
    st.markdown("<div class='main-header'>📜 Field History & Diagnostic Observation Log</div>", unsafe_allow_html=True)
    st.markdown("<div class='sub-header'>Permanent SQLite Records of Past Disease Detections, Sensor Context, and Agronomic Actions</div>", unsafe_allow_html=True)
    
    zone_filter = st.selectbox("Filter by Field Zone", ["All Zones", "Zone A (North Ridge)", "Zone B (Center Canal)", "Zone C (South Terrace)"])
    obs_list = get_observations(zone=zone_filter, limit=100)
    
    if obs_list:
        st.dataframe(pd.DataFrame(obs_list), use_container_width=True)
        
        # Display sample visual cards
        st.subheader("Observation Cards Preview")
        card_cols = st.columns(3)
        for i, o in enumerate(obs_list[:6]):
            with card_cols[i % 3]:
                st.markdown(f"""
                <div class='metric-card'>
                    <div style='font-size:11px; color:#777;'>{o.get('timestamp')}</div>
                    <h4 style='margin:4px 0; color:#1b5e20;'>{o.get('prediction')}</h4>
                    <div style='font-size:12px;'>Confidence: <b>{o.get('confidence',0)*100:.1f}%</b></div>
                    <div style='font-size:11px; color:#555;'>Zone: {o.get('zone')}</div>
                    <div style='font-size:11px; color:#333; margin-top:4px;'><i>{o.get('notes', '')}</i></div>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.info("No records match the selected filter.")

# =========================================================
# PAGE 9: MODEL PERFORMANCE
# =========================================================
elif nav_choice == "📊 Model Performance":
    st.markdown("<div class='main-header'>📊 Model Performance & Benchmark Verification</div>", unsafe_allow_html=True)
    st.markdown("<div class='sub-header'>Independent Test Set Evaluation (160 Unseen Images) | MobileNetV2 Deep Learning</div>", unsafe_allow_html=True)
    
    metrics = get_verified_evaluation_metrics()
    
    # Accuracy KPI Row
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-title'>Test Set Accuracy</div>
            <div class='metric-val'>{metrics['overall_accuracy']*100:.2f}%</div>
        </div>
        """, unsafe_allow_html=True)
    with m2:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-title'>Macro F1-Score</div>
            <div class='metric-val'>{metrics['macro_f1']*100:.2f}%</div>
        </div>
        """, unsafe_allow_html=True)
    with m3:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-title'>Weighted F1-Score</div>
            <div class='metric-val'>{metrics['weighted_f1']*100:.2f}%</div>
        </div>
        """, unsafe_allow_html=True)
    with m4:
        st.markdown("""
        <div class='metric-card'>
            <div class='metric-title'>TFLite Model Size</div>
            <div class='metric-val'>2.72 MB</div>
        </div>
        """, unsafe_allow_html=True)
        
    st.markdown("---")
    
    # Per-Class Metrics Table
    st.subheader("Class-Wise Classification Performance")
    pcm = metrics.get("per_class_metrics", {})
    if pcm:
        pcm_df = pd.DataFrame(pcm).T.reset_index().rename(columns={"index": "Class Name"})
        pcm_df["precision"] = pcm_df["precision"].apply(lambda v: f"{v*100:.2f}%")
        pcm_df["recall"] = pcm_df["recall"].apply(lambda v: f"{v*100:.2f}%")
        pcm_df["f1_score"] = pcm_df["f1_score"].apply(lambda v: f"{v*100:.2f}%")
        st.table(pcm_df)
        
    # Evaluation Plots
    st.subheader("Evaluation Visualizations")
    p_c1, p_c2 = st.columns(2)
    with p_c1:
        cm_path = os.path.join(PROJECT_ROOT, "reports", "confusion_matrix.png")
        if os.path.exists(cm_path):
            st.image(cm_path, caption="Confusion Matrix (Counts on 160 Test Samples)", use_container_width=True)
    with p_c2:
        tc_path = os.path.join(PROJECT_ROOT, "reports", "training_curves.png")
        if os.path.exists(tc_path):
            st.image(tc_path, caption="Training & Validation Loss / Accuracy Curves", use_container_width=True)

# =========================================================
# PAGE 10: REPORTS & EXPORT
# =========================================================
elif nav_choice == "📑 Reports & Export":
    st.markdown("<div class='main-header'>📑 Industry 4.0 Reports & Agronomic Data Export</div>", unsafe_allow_html=True)
    st.markdown("<div class='sub-header'>One-Click Automated CSV and ReportLab Multi-Page PDF Generation</div>", unsafe_allow_html=True)
    
    obs = get_observations()
    logs = get_sensor_logs()
    irrig = get_irrigation_history()
    
    col_pdf, col_csv = st.columns(2)
    
    with col_pdf:
        st.subheader("📄 Formal PDF Audit Report")
        st.markdown("""
        Compiles an official agronomic audit report containing:
        * Field Executive Summary & Health Index
        * MobileNetV2 Vision Diagnostic History
        * Smart Irrigation Water Accounting Logs
        * Academic & Industry 4.0 Certification Sign-Off
        """)
        
        pdf_bytes = generate_pdf_report(obs, sensor_logs=logs, irrigation_actions=irrig)
        st.download_button(
            label="📥 Download Official Project Report (PDF)",
            data=pdf_bytes,
            file_name=f"TurmericSense_Audit_Report_{datetime.now().strftime('%Y%m%d')}.pdf",
            mime="application/pdf",
            use_container_width=True
        )
        
    with col_csv:
        st.subheader("📊 Structured CSV Data Exports")
        st.markdown("Download raw SQLite data streams for independent statistical validation:")
        
        csv_obs = generate_csv_report(obs)
        st.download_button(
            label="📥 Download Field Observations (CSV)",
            data=csv_obs,
            file_name="turmericsense_observations.csv",
            mime="text/csv",
            use_container_width=True
        )
        
        csv_telemetry = generate_telemetry_csv(logs)
        st.download_button(
            label="📥 Download IoT Sensor Telemetry (CSV)",
            data=csv_telemetry,
            file_name="turmericsense_telemetry.csv",
            mime="text/csv",
            use_container_width=True
        )
        
        csv_irrig = generate_irrigation_csv(irrig)
        st.download_button(
            label="📥 Download Irrigation Actuation Logs (CSV)",
            data=csv_irrig,
            file_name="turmericsense_irrigation.csv",
            mime="text/csv",
            use_container_width=True
        )

# =========================================================
# PAGE 11: INDUSTRY 4.0 ARCHITECTURE
# =========================================================
elif nav_choice == "🏭 Industry 4.0 Architecture":
    st.markdown("<div class='main-header'>🏭 Industry 4.0 Cyber-Physical Architecture</div>", unsafe_allow_html=True)
    st.markdown("<div class='sub-header'>System Data Flow, Closed Feedback Loop & Industrial Concepts Matrix</div>", unsafe_allow_html=True)
    
    # Interactive Architecture Diagram
    st.subheader("1. Cyber-Physical Feedback Loop Architecture")
    fig_arch = cps_coord.render_architecture_diagram()
    st.plotly_chart(fig_arch, use_container_width=True)
    
    st.markdown("---")
    
    # Industry 4.0 Concepts Matrix
    st.subheader("2. Core Industry 4.0 Technology Implementation Matrix")
    for item in cps_coord.INDUSTRY_40_CONCEPTS:
        with st.expander(f"🔹 {item['concept']}"):
            st.markdown(f"**Academic Definition:** {item['definition']}")
            st.markdown(f"**Implementation in TurmericSense:** {item['implementation']}")
            c_a, c_b = st.columns(2)
            with c_a:
                st.markdown(f"**Source Code Module:** `{item['module']}`")
                st.markdown(f"**System Inputs:** {item['inputs']}")
                st.markdown(f"**Processing Algorithm:** {item['processing']}")
            with c_b:
                st.markdown(f"**System Outputs:** {item['outputs']}")
                st.markdown(f"**Practical Agronomic Benefit:** {item['benefits']}")

# =========================================================
# PAGE 12: SETTINGS & DEMONSTRATION SCENARIOS
# =========================================================
elif nav_choice == "⚙️ Settings & Demonstration Scenarios":
    st.markdown("<div class='main-header'>⚙️ Faculty Demonstration Scenarios & Threshold Configuration</div>", unsafe_allow_html=True)
    st.markdown("<div class='sub-header'>Reproducible End-to-End Scenarios for Viva & Academic Project Evaluation</div>", unsafe_allow_html=True)
    
    st.subheader("🎓 10 Reproducible Faculty Demonstration Scenarios")
    
    scen_col1, scen_col2 = st.columns(2)
    
    with scen_col1:
        st.markdown("#### Baseline & Environmental Scenarios")
        if st.button("🌿 Scenario 1: Healthy Turmeric Field Baseline", use_container_width=True):
            iot_engine.set_scenario("NORMAL")
            st.success("Loaded Scenario 1: Field microclimates stabilized at optimal levels (27.5°C, 72% Hum, 65% Soil Moisture).")
            st.session_state["nav_redirect"] = "🌐 Digital Twin"
            st.rerun()
            
        if st.button("🔍 Scenario 2: AI Leaf Disease Detection (Leaf Blotch)", use_container_width=True):
            st.session_state["nav_redirect"] = "🔍 AI Disease Detection"
            st.success("Redirecting to AI Disease Detection to test Leaf Blotch sample.")
            st.rerun()
            
        if st.button("☀️ Scenario 3: Drought Stress & Low Soil Moisture (<40%)", use_container_width=True):
            iot_engine.set_scenario("DROUGHT")
            st.warning("Loaded Scenario 3: Injected drought thermal stress in Zone C. Soil moisture dropping to 37.0%.")
            st.session_state["nav_redirect"] = "📡 IoT Sensor Monitoring"
            st.rerun()
            
        if st.button("🌧️ Scenario 4: High Humidity & Fungal Disease Risk (>90%)", use_container_width=True):
            iot_engine.set_scenario("HIGH_HUMIDITY")
            st.warning("Loaded Scenario 4: Injected high humidity (92.5%) in Zone A. Elevated risk of Taphrina leaf blotch.")
            st.session_state["nav_redirect"] = "🌐 Digital Twin"
            st.rerun()
            
        if st.button("💧 Scenario 5: Closed-Loop Automatic Irrigation Cycle", use_container_width=True):
            iot_engine.manual_override_values("Zone C (South Terrace)", moist=41.0)
            irrig_controller.pumps["Zone C (South Terrace)"]["mode"] = "AUTOMATIC"
            irrig_controller.evaluate_zone_rules("Zone C (South Terrace)", 41.0)
            st.success("Loaded Scenario 5: Automatic moisture trigger initiated! Zone C pump activated.")
            st.session_state["nav_redirect"] = "💧 Smart Irrigation & Automation"
            st.rerun()

    with scen_col2:
        st.markdown("#### Governance, Safety & Cyber-Physical Scenarios")
        if st.button("🤝 Scenario 6: Human-in-the-Loop Approved Irrigation", use_container_width=True):
            iot_engine.manual_override_values("Zone A (North Ridge)", moist=42.0)
            hitl_system.analyze_field_for_proposals(iot_engine.node_telemetry)
            st.success("Loaded Scenario 6: Generated pending irrigation proposal. Redirecting to HITL page.")
            st.session_state["nav_redirect"] = "🤝 Human-in-the-Loop Control"
            st.rerun()
            
        if st.button("🚫 Scenario 7: Rejected Irrigation Recommendation (Safety Proof)", use_container_width=True):
            st.info("Loaded Scenario 7: Navigate to HITL Control and click 'Reject Recommendation' to verify pump remains OFF.")
            st.session_state["nav_redirect"] = "🤝 Human-in-the-Loop Control"
            st.rerun()
            
        if st.button("⚠️ Scenario 8: IoT Sensor Hardware Disconnection Fault", use_container_width=True):
            iot_engine.inject_node_fault("ESP32-NODE-01", "DISCONNECT")
            st.error("Loaded Scenario 8: Injected hardware failure on ESP32-NODE-01. Automated pump locked out for safety.")
            st.session_state["nav_redirect"] = "📡 IoT Sensor Monitoring"
            st.rerun()
            
        if st.button("🛑 Scenario 9: Global Emergency Pump Stop Demonstration", use_container_width=True):
            irrig_controller.start_pump("Zone B (Center Canal)", mode="MANUAL", notes="Testing emergency stop")
            irrig_controller.emergency_stop_all(operator="Faculty Demonstration")
            st.error("Loaded Scenario 9: Emergency stop executed. All actuators halted.")
            st.session_state["nav_redirect"] = "💧 Smart Irrigation & Automation"
            st.rerun()
            
        if st.button("🌐 Scenario 10: Real-Time Digital Twin Live Synchronization", use_container_width=True):
            cps_coord.run_cycle(iot_engine, irrig_controller, hitl_system, digital_twin)
            st.success("Loaded Scenario 10: Executed full closed-loop synchronization cycle.")
            st.session_state["nav_redirect"] = "🌐 Digital Twin"
            st.rerun()

    st.markdown("---")
    
    # Environmental Alert Threshold Sliders
    st.subheader("⚙️ Configurable Environmental & Actuator Thresholds")
    current_thresh = get_thresholds()
    
    t_c1, t_c2, t_c3 = st.columns(3)
    with t_c1:
        t_min = st.slider("Min Temperature (°C)", 10.0, 30.0, float(current_thresh.get("temp_min", 20.0)))
        t_max = st.slider("Max Temperature (°C)", 30.0, 50.0, float(current_thresh.get("temp_max", 35.0)))
    with t_c2:
        h_min = st.slider("Min Humidity (%)", 30.0, 70.0, float(current_thresh.get("humidity_min", 60.0)))
        h_max = st.slider("Max Humidity (%)", 70.0, 99.0, float(current_thresh.get("humidity_max", 90.0)))
    with t_c3:
        s_min = st.slider("Irrigation Start Moisture (%)", 20.0, 60.0, float(current_thresh.get("irrigation_start_moisture", 45.0)))
        s_max = st.slider("Irrigation Target Moisture (%)", 60.0, 90.0, float(current_thresh.get("irrigation_target_moisture", 70.0)))
        
    if st.button("💾 Save Threshold Parameters", use_container_width=True):
        new_th = {
            "temp_min": t_min,
            "temp_max": t_max,
            "humidity_min": h_min,
            "humidity_max": h_max,
            "irrigation_start_moisture": s_min,
            "irrigation_target_moisture": s_max,
            "soil_moisture_min": s_min,
            "soil_moisture_max": 80.0
        }
        update_thresholds(new_th)
        st.success("Thresholds saved successfully to SQLite database!")
        st.rerun()
