"""
TurmericSense - IoT Telemetry & ESP32 Sensor Simulation Engine
Industry 4.0 Smart Agriculture - Telemetry Subsystem
"""

import os
import json
import random
import math
from datetime import datetime, timedelta
import pandas as pd
from src.database import (
    save_sensor_reading,
    get_sensor_logs,
    get_thresholds,
    add_notification,
    log_system_event,
    update_sensor_node_status,
    STANDARD_SENSOR_NODES
)

class IoTSimulationEngine:
    """
    Simulation engine for 3 ESP32 Edge Sensor Nodes monitoring Turmeric crops.
    Accurately models microclimate dynamics, solar diurnal heating, soil drying,
    and actuator (pump) moisture response.
    """
    
    SCENARIOS = {
        "NORMAL": {
            "name": "Normal Field Conditions",
            "description": "Optimal vegetative microclimate with stable soil moisture.",
            "temp_base": 27.5,
            "humidity_base": 72.0,
            "soil_base": 65.0,
            "noise": 0.5
        },
        "DROUGHT": {
            "name": "Drought & Moisture Stress",
            "description": "High ambient temperature with desiccating soil moisture (< 40%).",
            "temp_base": 34.8,
            "humidity_base": 42.0,
            "soil_base": 38.5,
            "noise": 0.8
        },
        "HIGH_HUMIDITY": {
            "name": "High Humidity & Fungal Disease Risk",
            "description": "Elevated humidity (> 88%) promoting Taphrina maculans (Leaf Blotch).",
            "temp_base": 26.2,
            "humidity_base": 91.5,
            "soil_base": 76.0,
            "noise": 0.6
        },
        "CRITICAL_MULTI": {
            "name": "Critical Multi-Zone Risk",
            "description": "Zone A fungal humidity, Zone B normal, Zone C severe drought deficit.",
            "temp_base": 31.0,
            "humidity_base": 68.0,
            "soil_base": 50.0,
            "noise": 1.2
        }
    }
    
    def __init__(self, db_path=None):
        self.db_path = db_path
        self.is_running = True
        self.current_scenario = "NORMAL"
        self.update_interval_sec = 5.0
        
        # In-memory transient telemetry cache for snappy UI reactivity
        self.node_telemetry = {
            "ESP32-NODE-01": {
                "zone": "Zone A (North Ridge)",
                "temperature": 27.8,
                "humidity": 78.5,
                "soil_moisture": 64.2,
                "battery": 94.2,
                "status": "ONLINE",
                "last_seen": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            },
            "ESP32-NODE-02": {
                "zone": "Zone B (Center Canal)",
                "temperature": 26.5,
                "humidity": 74.0,
                "soil_moisture": 68.5,
                "battery": 98.0,
                "status": "ONLINE",
                "last_seen": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            },
            "ESP32-NODE-03": {
                "zone": "Zone C (South Terrace)",
                "temperature": 32.4,
                "humidity": 52.0,
                "soil_moisture": 43.1,
                "battery": 89.5,
                "status": "ONLINE",
                "last_seen": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
        }

    def set_scenario(self, scenario_key):
        """Sets the active demonstration scenario."""
        if scenario_key in self.SCENARIOS:
            self.current_scenario = scenario_key
            scen = self.SCENARIOS[scenario_key]
            
            # Apply baseline shifts
            if scenario_key == "DROUGHT":
                self.node_telemetry["ESP32-NODE-03"]["temperature"] = 35.2
                self.node_telemetry["ESP32-NODE-03"]["humidity"] = 40.0
                self.node_telemetry["ESP32-NODE-03"]["soil_moisture"] = 37.0
            elif scenario_key == "HIGH_HUMIDITY":
                self.node_telemetry["ESP32-NODE-01"]["temperature"] = 26.0
                self.node_telemetry["ESP32-NODE-01"]["humidity"] = 92.5
                self.node_telemetry["ESP32-NODE-01"]["soil_moisture"] = 77.0
            elif scenario_key == "CRITICAL_MULTI":
                self.node_telemetry["ESP32-NODE-01"]["humidity"] = 93.0
                self.node_telemetry["ESP32-NODE-03"]["soil_moisture"] = 34.5
                self.node_telemetry["ESP32-NODE-03"]["temperature"] = 36.0
                
            log_system_event(
                "SCENARIO_LOADED",
                "IOT_SIMULATION",
                f"Activated scenario '{scen['name']}'",
                db_path=self.db_path
            )

    def step_simulation(self, active_pumps=None):
        """
        Advances the telemetry simulation by one time-step.
        
        active_pumps: dict mapping zone_name -> bool (is pump running?)
        """
        active_pumps = active_pumps or {}
        now = datetime.now()
        now_str = now.strftime("%Y-%m-%d %H:%M:%S")
        thresholds = get_thresholds(db_path=self.db_path)
        
        readings = []
        for node_id, data in self.node_telemetry.items():
            if data["status"] == "OFFLINE":
                continue
                
            zone = data["zone"]
            pump_on = active_pumps.get(zone, False)
            
            # Compute physical drift
            scen = self.SCENARIOS[self.current_scenario]
            noise_scale = scen["noise"]
            
            # Temperature random drift
            temp_delta = random.uniform(-0.3, 0.3) * noise_scale
            new_temp = round(max(15.0, min(45.0, data["temperature"] + temp_delta)), 1)
            
            # Humidity inverse drift with temp
            hum_delta = random.uniform(-0.6, 0.6) * noise_scale - (temp_delta * 0.8)
            new_hum = round(max(20.0, min(99.0, data["humidity"] + hum_delta)), 1)
            
            # Soil moisture: dries out naturally unless pump is ON
            if pump_on:
                # Irrigation absorption (+1.5% to +2.5% per step)
                moist_delta = random.uniform(1.5, 2.5)
            else:
                # Natural evapotranspiration loss (-0.1% to -0.4%)
                loss_factor = 0.15 if new_temp > 30.0 else 0.08
                moist_delta = -random.uniform(0.05, loss_factor)
                
            new_moist = round(max(10.0, min(95.0, data["soil_moisture"] + moist_delta)), 1)
            
            # Battery micro-drain
            new_batt = round(max(0.0, data["battery"] - 0.005), 1)
            
            data["temperature"] = new_temp
            data["humidity"] = new_hum
            data["soil_moisture"] = new_moist
            data["battery"] = new_batt
            data["last_seen"] = now_str
            
            # Check threshold breaches
            alert = None
            if new_moist < thresholds["soil_moisture_min"]:
                alert = f"Low Soil Moisture Alert ({new_moist}% < {thresholds['soil_moisture_min']}%)"
                add_notification(
                    "IRRIGATION", "WARNING",
                    f"Low Moisture: {zone}",
                    f"Soil moisture dropped to {new_moist}%. Minimum threshold is {thresholds['soil_moisture_min']}%.",
                    zone=zone, db_path=self.db_path
                )
            elif new_moist > thresholds["soil_moisture_max"]:
                alert = f"Excess Soil Moisture Alert ({new_moist}% > {thresholds['soil_moisture_max']}%)"
                add_notification(
                    "ENVIRONMENT", "WARNING",
                    f"Waterlogging Risk: {zone}",
                    f"Soil moisture reached {new_moist}%. Check furrow drainage.",
                    zone=zone, db_path=self.db_path
                )
            elif new_temp > thresholds["temp_max"]:
                alert = f"High Temperature Alert ({new_temp}°C > {thresholds['temp_max']}°C)"
                add_notification(
                    "ENVIRONMENT", "WARNING",
                    f"Thermal Stress: {zone}",
                    f"Canopy temperature reached {new_temp}°C.",
                    zone=zone, db_path=self.db_path
                )
            elif new_hum > thresholds["humidity_max"]:
                alert = f"High Humidity Alert ({new_hum}% > {thresholds['humidity_max']}%)"
                add_notification(
                    "DISEASE", "WARNING",
                    f"Fungal Infection Risk: {zone}",
                    f"Relative humidity at {new_hum}% increases risk of Taphrina leaf blotch.",
                    zone=zone, db_path=self.db_path
                )
                
            reading_dict = {
                "timestamp": now_str,
                "zone": zone,
                "device_id": node_id,
                "temperature": new_temp,
                "humidity": new_hum,
                "soil_moisture": new_moist,
                "is_simulated": True,
                "alert_triggered": alert
            }
            save_sensor_reading(reading_dict, db_path=self.db_path)
            readings.append(reading_dict)
            
        return readings

    def inject_node_fault(self, node_id, fault_type="DISCONNECT"):
        """Simulates sensor hardware faults for demonstration."""
        if node_id in self.node_telemetry:
            if fault_type == "DISCONNECT":
                self.node_telemetry[node_id]["status"] = "OFFLINE"
                update_sensor_node_status(node_id, "OFFLINE", db_path=self.db_path)
                add_notification(
                    "SENSOR", "CRITICAL",
                    f"Node Disconnected: {node_id}",
                    f"ESP32 node in {self.node_telemetry[node_id]['zone']} stopped telemetry heartbeat.",
                    zone=self.node_telemetry[node_id]["zone"], db_path=self.db_path
                )
            elif fault_type == "RECONNECT":
                self.node_telemetry[node_id]["status"] = "ONLINE"
                update_sensor_node_status(node_id, "ONLINE", db_path=self.db_path)
                add_notification(
                    "SENSOR", "INFO",
                    f"Node Restored: {node_id}",
                    f"ESP32 telemetry link re-established.",
                    zone=self.node_telemetry[node_id]["zone"], db_path=self.db_path
                )

    def manual_override_values(self, zone_name, temp=None, hum=None, moist=None):
        """Allows direct telemetry override for viva / faculty live testing."""
        for node_id, data in self.node_telemetry.items():
            if data["zone"] == zone_name:
                if temp is not None:
                    data["temperature"] = round(float(temp), 1)
                if hum is not None:
                    data["humidity"] = round(float(hum), 1)
                if moist is not None:
                    data["soil_moisture"] = round(float(moist), 1)
                data["last_seen"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                # Persist override snapshot
                save_sensor_reading({
                    "timestamp": data["last_seen"],
                    "zone": zone_name,
                    "device_id": node_id,
                    "temperature": data["temperature"],
                    "humidity": data["humidity"],
                    "soil_moisture": data["soil_moisture"],
                    "is_simulated": True,
                    "alert_triggered": "Manual Demonstration Override"
                }, db_path=self.db_path)
                break

    def get_mock_mqtt_packet(self, node_id):
        """
        Generates standard Industry 4.0 JSON payload formatted for an MQTT broker
        (e.g., topic: `turmericsense/telemetry/{node_id}`).
        Demonstrates physical hardware readiness for college presentation.
        """
        data = self.node_telemetry.get(node_id)
        if not data:
            return None
        return {
            "topic": f"turmericsense/nodes/{node_id}/telemetry",
            "payload": {
                "device_id": node_id,
                "zone": data["zone"],
                "protocol": "MQTT v5.0 / JSON",
                "timestamp": data["last_seen"],
                "status": data["status"],
                "battery_pct": data["battery"],
                "readings": {
                    "temperature_celsius": data["temperature"],
                    "humidity_percent": data["humidity"],
                    "soil_moisture_volumetric": data["soil_moisture"]
                },
                "metadata": {
                    "sensor_sht31": "OK",
                    "sensor_soil_capacitive": "OK",
                    "rssi_dbm": -64,
                    "is_simulated": True
                }
            }
        }
