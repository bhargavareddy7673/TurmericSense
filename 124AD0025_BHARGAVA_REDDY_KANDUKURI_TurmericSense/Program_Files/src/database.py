import os
import sqlite3
import json
from datetime import datetime, timedelta

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
DB_PATH = os.path.join(DATA_DIR, "turmericsense.db")

DEFAULT_THRESHOLDS = {
    "temp_min": 20.0,
    "temp_max": 35.0,
    "humidity_min": 60.0,
    "humidity_max": 90.0,
    "soil_moisture_min": 45.0,
    "soil_moisture_max": 80.0,
    "irrigation_start_moisture": 45.0,
    "irrigation_target_moisture": 70.0,
    "irrigation_max_duration_min": 15.0,
    "irrigation_flow_rate_lpm": 15.0,
    "sensor_update_interval_sec": 5.0
}

STANDARD_ZONES = [
    {
        "zone_id": "Zone A",
        "zone_name": "Zone A (North Ridge)",
        "crop_variety": "Curcuma longa (Prathibha)",
        "area_sq_m": 1200.0,
        "soil_type": "Red Sandy Loam",
        "status": "Warning (Leaf Blotch)",
        "risk_level": "Medium"
    },
    {
        "zone_id": "Zone B",
        "zone_name": "Zone B (Center Canal)",
        "crop_variety": "Curcuma longa (IISR Kedaram)",
        "area_sq_m": 1500.0,
        "soil_type": "Clay Loam",
        "status": "Healthy",
        "risk_level": "Low"
    },
    {
        "zone_id": "Zone C",
        "zone_name": "Zone C (South Terrace)",
        "crop_variety": "Curcuma longa (Alleppey Supreme)",
        "area_sq_m": 950.0,
        "soil_type": "Sandy Loam",
        "status": "Drought Stress",
        "risk_level": "High"
    }
]

STANDARD_SENSOR_NODES = [
    {
        "node_id": "ESP32-NODE-01",
        "zone_name": "Zone A (North Ridge)",
        "firmware_version": "v2.4.1-ind4.0",
        "status": "ONLINE",
        "battery_level": 94.2,
        "sensor_types": "SHT31 (Temp/Hum), Capacitive Soil Moisture v2"
    },
    {
        "node_id": "ESP32-NODE-02",
        "zone_name": "Zone B (Center Canal)",
        "firmware_version": "v2.4.1-ind4.0",
        "status": "ONLINE",
        "battery_level": 98.0,
        "sensor_types": "DHT22 (Temp/Hum), Capacitive Soil Moisture v2"
    },
    {
        "node_id": "ESP32-NODE-03",
        "zone_name": "Zone C (South Terrace)",
        "firmware_version": "v2.4.1-ind4.0",
        "status": "ONLINE",
        "battery_level": 89.5,
        "sensor_types": "SHT31 (Temp/Hum), Capacitive Soil Moisture v2"
    }
]

def get_connection(db_path=None):
    """Establishes an SQLite database connection."""
    if db_path is None:
        db_path = DB_PATH
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db(db_path=DB_PATH):
    """
    Initializes and non-destructively migrates the SQLite database schema
    for the Industry 4.0 TurmericSense system.
    """
    conn = get_connection(db_path)
    cur = conn.cursor()
    
    # 1. Observations Table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS observations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT NOT NULL,
        zone TEXT NOT NULL,
        image_filename TEXT,
        image_path TEXT,
        prediction TEXT NOT NULL,
        confidence REAL NOT NULL,
        is_leaf_focused INTEGER NOT NULL DEFAULT 1,
        foliage_mass REAL,
        rhizome_mass REAL,
        all_probabilities TEXT,
        severity TEXT,
        status TEXT,
        advisory TEXT,
        notes TEXT,
        sensor_temperature REAL,
        sensor_humidity REAL,
        sensor_soil_moisture REAL
    );
    """)
    
    # 2. Sensor Logs Table (IoT simulated/live telemetry)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS sensor_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT NOT NULL,
        zone TEXT NOT NULL,
        device_id TEXT NOT NULL,
        temperature REAL,
        humidity REAL,
        soil_moisture REAL,
        is_simulated INTEGER NOT NULL DEFAULT 1,
        alert_triggered TEXT
    );
    """)
    
    # 3. Environmental Thresholds Table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS environmental_thresholds (
        key TEXT PRIMARY KEY,
        value REAL NOT NULL,
        description TEXT
    );
    """)
    
    # 4. Field Zones Table (Industry 4.0 Spatial Model)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS field_zones (
        zone_id TEXT PRIMARY KEY,
        zone_name TEXT NOT NULL,
        crop_variety TEXT NOT NULL,
        area_sq_m REAL NOT NULL,
        soil_type TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'Healthy',
        risk_level TEXT NOT NULL DEFAULT 'Low',
        last_inspected TEXT
    );
    """)
    
    # 5. Sensor Nodes Table (Physical/Simulated Edge Nodes)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS sensor_nodes (
        node_id TEXT PRIMARY KEY,
        zone_name TEXT NOT NULL,
        firmware_version TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'ONLINE',
        battery_level REAL DEFAULT 100.0,
        sensor_types TEXT,
        last_heartbeat TEXT
    );
    """)
    
    # 6. Digital Twin State Table (Virtual Field Synchronization)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS digital_twin_state (
        zone_name TEXT PRIMARY KEY,
        crop_health TEXT NOT NULL DEFAULT 'Optimal',
        temperature REAL DEFAULT 28.0,
        humidity REAL DEFAULT 70.0,
        soil_moisture REAL DEFAULT 65.0,
        disease_risk TEXT DEFAULT 'LOW',
        sensor_status TEXT DEFAULT 'ONLINE',
        pump_status TEXT DEFAULT 'OFF',
        irrigation_status TEXT DEFAULT 'IDLE',
        latest_prediction TEXT DEFAULT 'Healthy Leaf',
        latest_confidence REAL DEFAULT 0.98,
        health_index REAL DEFAULT 95.0,
        last_updated TEXT NOT NULL
    );
    """)
    
    # 7. Irrigation Actions Table (Actuation & Water Accounting)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS irrigation_actions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT NOT NULL,
        zone TEXT NOT NULL,
        action TEXT NOT NULL,
        mode TEXT NOT NULL,
        duration_seconds REAL DEFAULT 0,
        soil_moisture_before REAL,
        soil_moisture_after REAL,
        water_consumed_liters REAL DEFAULT 0,
        triggered_by TEXT NOT NULL,
        notes TEXT
    );
    """)
    
    # 8. Human Approvals Table (Human-in-the-Loop HITL Workflow)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS human_approvals (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT NOT NULL,
        zone TEXT NOT NULL,
        recommendation_type TEXT NOT NULL,
        recommendation_text TEXT NOT NULL,
        reason TEXT NOT NULL,
        environmental_context TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'PENDING',
        action_taken TEXT,
        decided_by TEXT,
        decision_timestamp TEXT
    );
    """)
    
    # 9. Notifications Table (Centralized Alert Manager)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS notifications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT NOT NULL,
        zone TEXT,
        category TEXT NOT NULL,
        severity TEXT NOT NULL,
        title TEXT NOT NULL,
        message TEXT NOT NULL,
        is_read INTEGER DEFAULT 0
    );
    """)
    
    # 10. System Event Logs Table (Industry 4.0 Event Bus)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS system_event_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT NOT NULL,
        event_type TEXT NOT NULL,
        module TEXT NOT NULL,
        details TEXT,
        user_or_system TEXT DEFAULT 'SYSTEM'
    );
    """)
    
    conn.commit()
    
    # Seed default thresholds
    for k, v in DEFAULT_THRESHOLDS.items():
        cur.execute("INSERT OR IGNORE INTO environmental_thresholds (key, value, description) VALUES (?, ?, ?);",
                    (k, v, f"Default threshold for {k}"))
        
    # Seed standard zones if empty
    cur.execute("SELECT COUNT(*) as cnt FROM field_zones;")
    if cur.fetchone()["cnt"] == 0:
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        for z in STANDARD_ZONES:
            cur.execute("""
            INSERT OR REPLACE INTO field_zones (zone_id, zone_name, crop_variety, area_sq_m, soil_type, status, risk_level, last_inspected)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?);
            """, (z["zone_id"], z["zone_name"], z["crop_variety"], z["area_sq_m"], z["soil_type"], z["status"], z["risk_level"], now_str))
            
    # Seed sensor nodes if empty
    cur.execute("SELECT COUNT(*) as cnt FROM sensor_nodes;")
    if cur.fetchone()["cnt"] == 0:
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        for node in STANDARD_SENSOR_NODES:
            cur.execute("""
            INSERT OR REPLACE INTO sensor_nodes (node_id, zone_name, firmware_version, status, battery_level, sensor_types, last_heartbeat)
            VALUES (?, ?, ?, ?, ?, ?, ?);
            """, (node["node_id"], node["zone_name"], node["firmware_version"], node["status"], node["battery_level"], node["sensor_types"], now_str))

    # Seed digital twin state if empty
    cur.execute("SELECT COUNT(*) as cnt FROM digital_twin_state;")
    if cur.fetchone()["cnt"] == 0:
        seed_digital_twin_state(conn)
        
    # Check if baseline observations exist
    cur.execute("SELECT COUNT(*) as cnt FROM observations;")
    if cur.fetchone()["cnt"] == 0:
        seed_baseline_records(conn)
        
    # Check if notifications exist
    cur.execute("SELECT COUNT(*) as cnt FROM notifications;")
    if cur.fetchone()["cnt"] == 0:
        seed_baseline_notifications(conn)

    # Check if human approvals exist
    cur.execute("SELECT COUNT(*) as cnt FROM human_approvals;")
    if cur.fetchone()["cnt"] == 0:
        seed_baseline_approvals(conn)
        
    conn.commit()
    conn.close()

def seed_digital_twin_state(conn):
    """Initializes digital twin state across all 3 agricultural zones."""
    cur = conn.cursor()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    dt_seeds = [
        ("Zone A (North Ridge)", "Mild Stress", 28.2, 84.0, 68.0, "MEDIUM", "ONLINE", "OFF", "IDLE", "Leaf Blotch", 0.9950, 78.5, now_str),
        ("Zone B (Center Canal)", "Optimal", 27.0, 72.0, 64.0, "LOW", "ONLINE", "OFF", "IDLE", "Healthy Leaf", 0.9985, 96.0, now_str),
        ("Zone C (South Terrace)", "Moisture Stress", 33.5, 48.0, 41.5, "HIGH", "ONLINE", "OFF", "RECOMMENDED", "Dry Leaf", 0.8840, 62.0, now_str)
    ]
    cur.executemany("""
    INSERT OR REPLACE INTO digital_twin_state (
        zone_name, crop_health, temperature, humidity, soil_moisture, disease_risk,
        sensor_status, pump_status, irrigation_status, latest_prediction, latest_confidence, health_index, last_updated
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, dt_seeds)

def seed_baseline_notifications(conn):
    """Seeds realistic notifications for demonstration."""
    cur = conn.cursor()
    now = datetime.now()
    notifs = [
        ((now - timedelta(hours=1)).strftime("%Y-%m-%d %H:%M:%S"), "Zone C (South Terrace)", "IRRIGATION", "WARNING", "Soil Moisture Below Threshold", "Zone C soil moisture has dropped to 41.5% (Threshold: 45.0%). Drip irrigation recommended.", 0),
        ((now - timedelta(hours=3)).strftime("%Y-%m-%d %H:%M:%S"), "Zone A (North Ridge)", "DISEASE", "WARNING", "Fungal Leaf Blotch Detected", "MobileNetV2 identified Leaf Blotch (Taphrina maculans) with 99.5% confidence.", 0),
        ((now - timedelta(hours=6)).strftime("%Y-%m-%d %H:%M:%S"), "Zone B (Center Canal)", "SYSTEM", "INFO", "ESP32 Telemetry Synchronized", "Node ESP32-NODE-02 transmitted microclimate batch without packet drop.", 1)
    ]
    cur.executemany("""
    INSERT INTO notifications (timestamp, zone, category, severity, title, message, is_read)
    VALUES (?, ?, ?, ?, ?, ?, ?);
    """, notifs)

def seed_baseline_approvals(conn):
    """Seeds baseline HITL approval tasks."""
    cur = conn.cursor()
    now = datetime.now()
    approvals = [
        (
            now.strftime("%Y-%m-%d %H:%M:%S"),
            "Zone C (South Terrace)",
            "IRRIGATION",
            "Initiate 12-minute Drip Irrigation Cycle (~180 Liters)",
            "Current soil moisture is 41.5%, which is below the safe threshold of 45.0%. Evapotranspiration is elevated due to 33.5°C ambient temperature.",
            json.dumps({"temperature": 33.5, "humidity": 48.0, "soil_moisture": 41.5, "pump": "OFF"}),
            "PENDING",
            None,
            None,
            None
        ),
        (
            (now - timedelta(days=1)).strftime("%Y-%m-%d 14:00:00"),
            "Zone A (North Ridge)",
            "DISEASE_SPRAY",
            "Authorize Copper Oxychloride (0.25%) foliar spray",
            "Active Taphrina maculans lesions detected in localized foliage sector.",
            json.dumps({"disease": "Leaf Blotch", "confidence": 0.9950, "temperature": 28.2}),
            "APPROVED",
            "Spray schedule dispatched to farm operator.",
            "Lead Agronomist",
            (now - timedelta(days=1, hours=-1)).strftime("%Y-%m-%d 15:00:00")
        )
    ]
    cur.executemany("""
    INSERT INTO human_approvals (timestamp, zone, recommendation_type, recommendation_text, reason, environmental_context, status, action_taken, decided_by, decision_timestamp)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, approvals)

def seed_baseline_records(conn):
    """Seeds realistic field baseline observations across Zones A, B, and C."""
    cur = conn.cursor()
    now = datetime.now()
    
    sample_records = [
        # Zone A - North Ridge
        (
            (now - timedelta(days=6)).strftime("%Y-%m-%d 09:30:00"),
            "Zone A (North Ridge)",
            "Leaf Blotch00001.JPG",
            "dataset/Leaf Blotch/Leaf Blotch00001.JPG",
            "Leaf Blotch",
            0.9989,
            1,
            1.0000,
            0.0000,
            json.dumps({"Leaf Blotch": 0.9989, "Healthy Leaf": 0.0010, "Dry Leaf": 0.0001}),
            "High (Active Pathogen)",
            "Fungal Leaf Blotch (Taphrina maculans)",
            "Oblong brown-to-yellowish necrotic blotches observed on leaf lamina. Apply Copper Oxychloride 0.25% spray.",
            "Initial foliar blotch spots spotted along row 4 near shade border.",
            27.5,
            88.0,
            72.0
        ),
        (
            (now - timedelta(days=4)).strftime("%Y-%m-%d 10:15:00"),
            "Zone A (North Ridge)",
            "Leaf Blotch00002.JPG",
            "dataset/Leaf Blotch/Leaf Blotch00002.JPG",
            "Leaf Blotch",
            0.9950,
            1,
            0.9980,
            0.0020,
            json.dumps({"Leaf Blotch": 0.9950, "Healthy Leaf": 0.0030, "Dry Leaf": 0.0020}),
            "High (Active Pathogen)",
            "Fungal Leaf Blotch (Taphrina maculans)",
            "Copper Oxychloride spray applied 2 days prior. Pruning damaged leaves.",
            "Follow-up scouting. Disease contained to localized cluster.",
            28.2,
            82.0,
            68.0
        ),
        (
            (now - timedelta(days=1)).strftime("%Y-%m-%d 11:00:00"),
            "Zone A (North Ridge)",
            "Healthy Leaf00003.JPG",
            "dataset/Healthy Leaf/Healthy Leaf00003.JPG",
            "Healthy Leaf",
            0.9990,
            1,
            1.0000,
            0.0000,
            json.dumps({"Healthy Leaf": 0.9990, "Leaf Blotch": 0.0008, "Dry Leaf": 0.0002}),
            "None (Healthy)",
            "Optimal Vegetative Canopy",
            "Canopy recovery in Zone A. No new active lesions.",
            "New flush leaves appearing vigorous and green.",
            29.0,
            74.0,
            65.0
        ),
        # Zone B - Center Canal
        (
            (now - timedelta(days=5)).strftime("%Y-%m-%d 08:45:00"),
            "Zone B (Center Canal)",
            "Healthy Leaf00001.JPG",
            "dataset/Healthy Leaf/Healthy Leaf00001.JPG",
            "Healthy Leaf",
            1.0000,
            1,
            1.0000,
            0.0000,
            json.dumps({"Healthy Leaf": 1.0000, "Leaf Blotch": 0.0000, "Dry Leaf": 0.0000}),
            "None (Healthy)",
            "Optimal Vegetative Canopy",
            "Optimal growth. Balanced NPK application.",
            "Dense lush canopy, good soil drainage along canal.",
            26.8,
            76.0,
            70.0
        ),
        (
            (now - timedelta(days=2)).strftime("%Y-%m-%d 14:20:00"),
            "Zone B (Center Canal)",
            "Healthy Leaf00002.JPG",
            "dataset/Healthy Leaf/Healthy Leaf00002.JPG",
            "Healthy Leaf",
            0.9985,
            1,
            1.0000,
            0.0000,
            json.dumps({"Healthy Leaf": 0.9985, "Leaf Blotch": 0.0010, "Dry Leaf": 0.0005}),
            "None (Healthy)",
            "Optimal Vegetative Canopy",
            "Routine maintenance. Continue scheduled drip irrigation.",
            "Canopy density high, healthy chlorophyll coloration.",
            30.1,
            69.0,
            62.0
        ),
        # Zone C - South Terrace
        (
            (now - timedelta(days=7)).strftime("%Y-%m-%d 15:30:00"),
            "Zone C (South Terrace)",
            "Dry Leaf00001.JPG",
            "dataset/Dry Leaf/Dry Leaf00001.JPG",
            "Dry Leaf",
            0.7614,
            1,
            1.0000,
            0.0000,
            json.dumps({"Dry Leaf": 0.7614, "Leaf Blotch": 0.2381, "Healthy Leaf": 0.0005}),
            "Moderate to High",
            "Severe Desiccation / Moisture Stress",
            "Check soil moisture tension immediately. Ensure drip irrigation schedule is maintained.",
            "Upper terrace plot showing sun scorch and dry tips after hot dry spell.",
            34.5,
            42.0,
            38.0
        ),
        (
            (now - timedelta(days=3)).strftime("%Y-%m-%d 16:10:00"),
            "Zone C (South Terrace)",
            "Dry Leaf00002.JPG",
            "dataset/Dry Leaf/Dry Leaf00002.JPG",
            "Dry Leaf",
            0.8840,
            1,
            0.9990,
            0.0010,
            json.dumps({"Dry Leaf": 0.8840, "Leaf Blotch": 0.1150, "Healthy Leaf": 0.0010}),
            "Moderate to High",
            "Severe Desiccation / Moisture Stress",
            "Mulched with paddy straw to conserve root zone moisture.",
            "Applied organic mulch, drip cycle adjusted to morning and evening.",
            32.0,
            55.0,
            52.0
        ),
        (
            (now - timedelta(hours=18)).strftime("%Y-%m-%d 11:45:00"),
            "Zone C (South Terrace)",
            "Healthy Leaf00004.JPG",
            "dataset/Healthy Leaf/Healthy Leaf00004.JPG",
            "Healthy Leaf",
            0.9780,
            1,
            1.0000,
            0.0000,
            json.dumps({"Healthy Leaf": 0.9780, "Dry Leaf": 0.0210, "Leaf Blotch": 0.0010}),
            "None (Healthy)",
            "Optimal Vegetative Canopy",
            "Moisture stress alleviated. New central leaves healthy.",
            "Terrace moisture levels stabilized after mulching.",
            29.8,
            68.0,
            64.0
        )
    ]
    
    cur.executemany("""
    INSERT INTO observations (
        timestamp, zone, image_filename, image_path, prediction, confidence,
        is_leaf_focused, foliage_mass, rhizome_mass, all_probabilities,
        severity, status, advisory, notes,
        sensor_temperature, sensor_humidity, sensor_soil_moisture
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, sample_records)
    
    sensor_samples = []
    zones = ["Zone A (North Ridge)", "Zone B (Center Canal)", "Zone C (South Terrace)"]
    for i in range(24):
        t_stamp = (now - timedelta(hours=i * 2)).strftime("%Y-%m-%d %H:%M:%S")
        for z_idx, z in enumerate(zones):
            temp = 25.0 + 5.0 * (z_idx + 0.5) * (1 if i % 12 > 4 else -0.5)
            hum = 75.0 - 5.0 * z_idx + (10 if i % 12 < 4 else -5)
            moist = 68.0 - 6.0 * z_idx
            alert = None
            if temp > 34.0:
                alert = "High Temperature Alert"
            elif moist < 45.0:
                alert = "Low Soil Moisture Alert"
            sensor_samples.append((
                t_stamp,
                z,
                f"ESP32-NODE-0{z_idx+1}",
                round(temp, 1),
                round(hum, 1),
                round(moist, 1),
                1,
                alert
            ))
            
    cur.executemany("""
    INSERT INTO sensor_logs (
        timestamp, zone, device_id, temperature, humidity, soil_moisture, is_simulated, alert_triggered
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?);
    """, sensor_samples)
    
    conn.commit()

# --- CRUD for Observations ---
def save_observation(data, db_path=DB_PATH):
    """Inserts a new crop observation into SQLite."""
    conn = get_connection(db_path)
    cur = conn.cursor()
    cur.execute("""
    INSERT INTO observations (
        timestamp, zone, image_filename, image_path, prediction, confidence,
        is_leaf_focused, foliage_mass, rhizome_mass, all_probabilities,
        severity, status, advisory, notes,
        sensor_temperature, sensor_humidity, sensor_soil_moisture
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, (
        data.get("timestamp", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        data["zone"],
        data.get("image_filename"),
        data.get("image_path"),
        data["prediction"],
        data["confidence"],
        1 if data.get("is_leaf_focused", True) else 0,
        data.get("foliage_mass", 1.0),
        data.get("rhizome_mass", 0.0),
        json.dumps(data.get("all_probabilities", {})),
        data.get("severity", "Unknown"),
        data.get("status", ""),
        data.get("advisory", ""),
        data.get("notes", ""),
        data.get("sensor_temperature"),
        data.get("sensor_humidity"),
        data.get("sensor_soil_moisture")
    ))
    conn.commit()
    obs_id = cur.lastrowid
    conn.close()
    
    # Sync with Digital Twin state
    update_digital_twin_from_observation(data, db_path=db_path)
    log_system_event("OBSERVATION_SAVED", "AI_DIAGNOSIS", f"Diagnosis '{data['prediction']}' saved for {data['zone']}", db_path=db_path)
    return obs_id

def get_observations(zone=None, limit=500, db_path=DB_PATH):
    """Retrieves field observations with optional zone filtering."""
    conn = get_connection(db_path)
    cur = conn.cursor()
    if zone and zone != "All Zones":
        cur.execute("SELECT * FROM observations WHERE zone = ? ORDER BY timestamp DESC LIMIT ?;", (zone, limit))
    else:
        cur.execute("SELECT * FROM observations ORDER BY timestamp DESC LIMIT ?;", (limit,))
    rows = cur.fetchall()
    results = [dict(r) for r in rows]
    conn.close()
    return results

# --- CRUD for Environmental Thresholds ---
def get_thresholds(db_path=DB_PATH):
    """Loads current environmental and irrigation alert thresholds."""
    conn = get_connection(db_path)
    cur = conn.cursor()
    cur.execute("SELECT key, value FROM environmental_thresholds;")
    rows = cur.fetchall()
    thresh = {r["key"]: r["value"] for r in rows}
    conn.close()
    for k, v in DEFAULT_THRESHOLDS.items():
        thresh.setdefault(k, v)
    return thresh

def update_thresholds(new_thresholds, db_path=DB_PATH):
    """Updates threshold parameters in database."""
    conn = get_connection(db_path)
    cur = conn.cursor()
    for k, v in new_thresholds.items():
        cur.execute("INSERT OR REPLACE INTO environmental_thresholds (key, value) VALUES (?, ?);", (k, float(v)))
    conn.commit()
    conn.close()
    log_system_event("THRESHOLD_UPDATE", "SETTINGS", f"Updated thresholds: {list(new_thresholds.keys())}", db_path=db_path)

# --- CRUD for Sensor Telemetry ---
def save_sensor_reading(data, db_path=DB_PATH):
    """Inserts an IoT sensor telemetry log and triggers alerts if necessary."""
    conn = get_connection(db_path)
    cur = conn.cursor()
    cur.execute("""
    INSERT INTO sensor_logs (
        timestamp, zone, device_id, temperature, humidity, soil_moisture, is_simulated, alert_triggered
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?);
    """, (
        data.get("timestamp", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        data["zone"],
        data.get("device_id", "ESP32-GENERIC"),
        data.get("temperature"),
        data.get("humidity"),
        data.get("soil_moisture"),
        1 if data.get("is_simulated", True) else 0,
        data.get("alert_triggered")
    ))
    conn.commit()
    conn.close()

def get_sensor_logs(zone=None, limit=200, db_path=DB_PATH):
    """Retrieves IoT sensor history with simulated/live flag."""
    conn = get_connection(db_path)
    cur = conn.cursor()
    if zone and zone != "All Zones":
        cur.execute("SELECT * FROM sensor_logs WHERE zone = ? ORDER BY timestamp DESC LIMIT ?;", (zone, limit))
    else:
        cur.execute("SELECT * FROM sensor_logs ORDER BY timestamp DESC LIMIT ?;", (limit,))
    rows = cur.fetchall()
    results = [dict(r) for r in rows]
    conn.close()
    return results

# --- CRUD for Digital Twin State ---
def get_digital_twin_state(zone_name=None, db_path=DB_PATH):
    """Retrieves virtual field state for digital twin representation."""
    conn = get_connection(db_path)
    cur = conn.cursor()
    if zone_name and zone_name != "All Zones":
        cur.execute("SELECT * FROM digital_twin_state WHERE zone_name = ?;", (zone_name,))
        row = cur.fetchone()
        conn.close()
        return dict(row) if row else None
    else:
        cur.execute("SELECT * FROM digital_twin_state ORDER BY zone_name ASC;")
        rows = cur.fetchall()
        conn.close()
        return [dict(r) for r in rows]

def update_digital_twin_state(zone_name, updates, db_path=DB_PATH):
    """Updates digital twin state attributes for a specified zone."""
    conn = get_connection(db_path)
    cur = conn.cursor()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    updates["last_updated"] = now_str
    
    fields = []
    values = []
    for k, v in updates.items():
        fields.append(f"{k} = ?")
        values.append(v)
    values.append(zone_name)
    
    cur.execute(f"UPDATE digital_twin_state SET {', '.join(fields)} WHERE zone_name = ?;", values)
    conn.commit()
    conn.close()

def update_digital_twin_from_observation(obs_data, db_path=DB_PATH):
    """Synchronizes digital twin state upon a new crop disease observation."""
    zone = obs_data.get("zone")
    pred = obs_data.get("prediction", "Healthy Leaf")
    conf = obs_data.get("confidence", 0.95)
    
    health = "Optimal"
    risk = "LOW"
    health_idx = 95.0
    
    if "Blotch" in pred:
        health = "Infected (Leaf Blotch)"
        risk = "HIGH"
        health_idx = 45.0
    elif "Dry" in pred:
        health = "Desiccated / Moisture Stress"
        risk = "MEDIUM"
        health_idx = 60.0
    elif "Disease" in pred:
        health = "Critical (Rhizome Rot)"
        risk = "CRITICAL"
        health_idx = 30.0
        
    updates = {
        "crop_health": health,
        "disease_risk": risk,
        "latest_prediction": pred,
        "latest_confidence": conf,
        "health_index": health_idx
    }
    update_digital_twin_state(zone, updates, db_path=db_path)

# --- CRUD for Zones & Nodes ---
def get_zones(db_path=DB_PATH):
    """Retrieves all registered agricultural field zones."""
    conn = get_connection(db_path)
    cur = conn.cursor()
    cur.execute("SELECT * FROM field_zones ORDER BY zone_id ASC;")
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_sensor_nodes(db_path=DB_PATH):
    """Retrieves all registered sensor nodes and their live status."""
    conn = get_connection(db_path)
    cur = conn.cursor()
    cur.execute("SELECT * FROM sensor_nodes ORDER BY node_id ASC;")
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def update_sensor_node_status(node_id, status, battery_level=None, db_path=DB_PATH):
    """Updates connectivity and battery status of an IoT sensor node."""
    conn = get_connection(db_path)
    cur = conn.cursor()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if battery_level is not None:
        cur.execute("UPDATE sensor_nodes SET status = ?, battery_level = ?, last_heartbeat = ? WHERE node_id = ?;",
                    (status, battery_level, now_str, node_id))
    else:
        cur.execute("UPDATE sensor_nodes SET status = ?, last_heartbeat = ? WHERE node_id = ?;",
                    (status, now_str, node_id))
    conn.commit()
    conn.close()

# --- CRUD for Irrigation Actions ---
def log_irrigation_action(action_data, db_path=DB_PATH):
    """Records an automated or manual irrigation event."""
    conn = get_connection(db_path)
    cur = conn.cursor()
    cur.execute("""
    INSERT INTO irrigation_actions (
        timestamp, zone, action, mode, duration_seconds, soil_moisture_before,
        soil_moisture_after, water_consumed_liters, triggered_by, notes
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, (
        action_data.get("timestamp", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        action_data["zone"],
        action_data["action"],
        action_data.get("mode", "AUTOMATIC"),
        action_data.get("duration_seconds", 0),
        action_data.get("soil_moisture_before"),
        action_data.get("soil_moisture_after"),
        action_data.get("water_consumed_liters", 0),
        action_data.get("triggered_by", "System Rule"),
        action_data.get("notes", "")
    ))
    conn.commit()
    action_id = cur.lastrowid
    conn.close()
    log_system_event("IRRIGATION_ACTION", "ACTUATOR", f"Irrigation {action_data['action']} in {action_data['zone']} ({action_data.get('mode')})", db_path=db_path)
    return action_id

def get_irrigation_history(zone=None, limit=100, db_path=DB_PATH):
    """Retrieves irrigation actuation history."""
    conn = get_connection(db_path)
    cur = conn.cursor()
    if zone and zone != "All Zones":
        cur.execute("SELECT * FROM irrigation_actions WHERE zone = ? ORDER BY timestamp DESC LIMIT ?;", (zone, limit))
    else:
        cur.execute("SELECT * FROM irrigation_actions ORDER BY timestamp DESC LIMIT ?;", (limit,))
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]

# --- CRUD for Human-in-the-Loop Approvals ---
def create_human_approval(data, db_path=DB_PATH):
    """Submits a rule-based or AI recommendation for human agronomist review."""
    conn = get_connection(db_path)
    cur = conn.cursor()
    
    # Check for existing pending approval to prevent duplicates
    cur.execute("""
    SELECT id FROM human_approvals
    WHERE zone = ? AND recommendation_type = ? AND status = 'PENDING';
    """, (data["zone"], data["recommendation_type"]))
    existing = cur.fetchone()
    if existing:
        conn.close()
        return existing["id"]
        
    cur.execute("""
    INSERT INTO human_approvals (
        timestamp, zone, recommendation_type, recommendation_text, reason,
        environmental_context, status, action_taken, decided_by, decision_timestamp
    ) VALUES (?, ?, ?, ?, ?, ?, 'PENDING', NULL, NULL, NULL);
    """, (
        data.get("timestamp", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        data["zone"],
        data["recommendation_type"],
        data["recommendation_text"],
        data["reason"],
        json.dumps(data.get("environmental_context", {}))
    ))
    conn.commit()
    app_id = cur.lastrowid
    conn.close()
    
    # Emit alert notification for pending action
    add_notification(
        category="HITL",
        severity="WARNING",
        title=f"Approval Required: {data['recommendation_type']} ({data['zone']})",
        message=data['recommendation_text'],
        zone=data['zone'],
        db_path=db_path
    )
    log_system_event("HITL_PROPOSAL", "DECISION_SUPPORT", f"New approval requested: {data['recommendation_type']} in {data['zone']}", db_path=db_path)
    return app_id

def get_human_approvals(status=None, limit=50, db_path=DB_PATH):
    """Retrieves human approval tasks with optional status filter."""
    conn = get_connection(db_path)
    cur = conn.cursor()
    if status:
        cur.execute("SELECT * FROM human_approvals WHERE status = ? ORDER BY timestamp DESC LIMIT ?;", (status, limit))
    else:
        cur.execute("SELECT * FROM human_approvals ORDER BY timestamp DESC LIMIT ?;", (limit,))
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def decide_human_approval(approval_id, decision, decided_by="Farmer (Admin)", action_notes=None, db_path=DB_PATH):
    """Applies human agronomist approval or rejection."""
    conn = get_connection(db_path)
    cur = conn.cursor()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur.execute("""
    UPDATE human_approvals
    SET status = ?, decided_by = ?, decision_timestamp = ?, action_taken = ?
    WHERE id = ?;
    """, (decision, decided_by, now_str, action_notes or f"Marked {decision} by {decided_by}", approval_id))
    conn.commit()
    conn.close()
    
    add_notification(
        category="HITL",
        severity="INFO" if decision == "APPROVED" else "WARNING",
        title=f"Decision Logged: {decision}",
        message=f"Recommendation #{approval_id} was {decision} by {decided_by}.",
        db_path=db_path
    )
    log_system_event("HITL_DECISION", "HITL_WORKFLOW", f"Approval #{approval_id} -> {decision} by {decided_by}", db_path=db_path)

# --- CRUD for Notifications & Event Logs ---
def add_notification(category, severity, title, message, zone=None, db_path=DB_PATH):
    """Adds a notification with duplicate suppression within recent window."""
    conn = get_connection(db_path)
    cur = conn.cursor()
    now = datetime.now()
    now_str = now.strftime("%Y-%m-%d %H:%M:%S")
    recent_cut = (now - timedelta(minutes=10)).strftime("%Y-%m-%d %H:%M:%S")
    
    # Deduplication check
    cur.execute("""
    SELECT id FROM notifications
    WHERE title = ? AND category = ? AND timestamp > ?;
    """, (title, category, recent_cut))
    if cur.fetchone():
        conn.close()
        return None
        
    cur.execute("""
    INSERT INTO notifications (timestamp, zone, category, severity, title, message, is_read)
    VALUES (?, ?, ?, ?, ?, ?, 0);
    """, (now_str, zone, category, severity, title, message))
    conn.commit()
    nid = cur.lastrowid
    conn.close()
    return nid

def get_notifications(limit=50, unread_only=False, db_path=DB_PATH):
    """Retrieves notifications."""
    conn = get_connection(db_path)
    cur = conn.cursor()
    if unread_only:
        cur.execute("SELECT * FROM notifications WHERE is_read = 0 ORDER BY timestamp DESC LIMIT ?;", (limit,))
    else:
        cur.execute("SELECT * FROM notifications ORDER BY timestamp DESC LIMIT ?;", (limit,))
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def mark_notification_read(notif_id=None, db_path=DB_PATH):
    """Marks a notification or all notifications as read."""
    conn = get_connection(db_path)
    cur = conn.cursor()
    if notif_id is not None:
        cur.execute("UPDATE notifications SET is_read = 1 WHERE id = ?;", (notif_id,))
    else:
        cur.execute("UPDATE notifications SET is_read = 1;")
    conn.commit()
    conn.close()

def log_system_event(event_type, module, details=None, user_or_system="SYSTEM", db_path=DB_PATH):
    """Appends an event to the Industry 4.0 system event bus."""
    conn = get_connection(db_path)
    cur = conn.cursor()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur.execute("""
    INSERT INTO system_event_logs (timestamp, event_type, module, details, user_or_system)
    VALUES (?, ?, ?, ?, ?);
    """, (now_str, event_type, module, details or "", user_or_system))
    conn.commit()
    conn.close()

def get_system_event_logs(limit=100, db_path=DB_PATH):
    """Retrieves system event logs."""
    conn = get_connection(db_path)
    cur = conn.cursor()
    cur.execute("SELECT * FROM system_event_logs ORDER BY timestamp DESC LIMIT ?;", (limit,))
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]

if __name__ == "__main__":
    init_db()
    print(f"Database initialized and verified at {DB_PATH}")
    print(f"Zones: {len(get_zones())} | Nodes: {len(get_sensor_nodes())} | DT States: {len(get_digital_twin_state())}")
