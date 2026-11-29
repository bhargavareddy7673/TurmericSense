"""
TurmericSense - Smart Irrigation & Actuation Subsystem
Industry 4.0 Closed-Loop Feedback Control
"""

import os
import json
from datetime import datetime
from src.database import (
    log_irrigation_action,
    get_irrigation_history,
    get_thresholds,
    update_digital_twin_state,
    add_notification,
    log_system_event,
    get_digital_twin_state
)

class SmartIrrigationController:
    """
    Industry 4.0 Actuator Controller managing simulated agricultural water pumps.
    Enforces hysteresis thresholds, maximum runtimes, emergency halts, and water accounting.
    """
    
    MODES = ["AUTOMATIC", "MANUAL", "HUMAN_APPROVAL"]
    
    def __init__(self, db_path=None):
        self.db_path = db_path
        
        # State of pumps per zone
        self.pumps = {
            "Zone A (North Ridge)": {
                "status": "OFF",
                "mode": "AUTOMATIC",
                "started_at": None,
                "duration_seconds": 0,
                "target_moisture": 70.0,
                "start_moisture": 45.0,
                "water_liters_total": 0.0,
                "flow_rate_lpm": 15.0  # standard 1/2 inch drip line flow
            },
            "Zone B (Center Canal)": {
                "status": "OFF",
                "mode": "AUTOMATIC",
                "started_at": None,
                "duration_seconds": 0,
                "target_moisture": 70.0,
                "start_moisture": 45.0,
                "water_liters_total": 0.0,
                "flow_rate_lpm": 15.0
            },
            "Zone C (South Terrace)": {
                "status": "OFF",
                "mode": "AUTOMATIC",
                "started_at": None,
                "duration_seconds": 0,
                "target_moisture": 70.0,
                "start_moisture": 45.0,
                "water_liters_total": 0.0,
                "flow_rate_lpm": 15.0
            }
        }

    def evaluate_zone_rules(self, zone_name, current_moisture, sensor_status="ONLINE"):
        """
        Evaluates closed-loop feedback rules:
        - If AUTO mode & moisture < start_threshold -> start pump.
        - If pump running & moisture >= target_threshold -> stop pump.
        - If sensor offline -> safety lockout.
        """
        if zone_name not in self.pumps:
            return "UNKNOWN_ZONE"
            
        pump = self.pumps[zone_name]
        thresholds = get_thresholds(db_path=self.db_path)
        start_thresh = thresholds.get("irrigation_start_moisture", 45.0)
        stop_thresh = thresholds.get("irrigation_target_moisture", 70.0)
        max_duration_sec = thresholds.get("irrigation_max_duration_min", 15.0) * 60.0
        
        # Safety lockout: if sensor is offline or invalid reading
        if sensor_status != "ONLINE" or current_moisture is None or current_moisture <= 0:
            if pump["status"] == "ON":
                self.stop_pump(zone_name, reason="Sensor fault safety shutdown")
            return "SAFETY_LOCKOUT"
            
        # Automatic mode decision logic
        if pump["mode"] == "AUTOMATIC":
            if pump["status"] == "OFF" and current_moisture < start_thresh:
                # Trigger automatic pump start
                self.start_pump(
                    zone_name=zone_name,
                    mode="AUTOMATIC",
                    soil_moisture=current_moisture,
                    notes=f"Auto start: Soil moisture {current_moisture}% < {start_thresh}%"
                )
                return "AUTO_STARTED"
                
            elif pump["status"] == "ON":
                # Check target moisture achieved
                if current_moisture >= stop_thresh:
                    self.stop_pump(
                        zone_name=zone_name,
                        soil_moisture=current_moisture,
                        reason=f"Target moisture achieved ({current_moisture}% >= {stop_thresh}%)"
                    )
                    return "AUTO_STOPPED_TARGET"
                    
                # Check maximum runtime safety cutoff
                if pump["duration_seconds"] >= max_duration_sec:
                    self.stop_pump(
                        zone_name=zone_name,
                        soil_moisture=current_moisture,
                        reason=f"Max runtime reached ({max_duration_sec/60:.1f} min limit)"
                    )
                    return "AUTO_STOPPED_TIMEOUT"
                    
        return "IDLE"

    def start_pump(self, zone_name, mode="MANUAL", soil_moisture=None, notes=""):
        """Activates a simulated water pump with safety checks."""
        if zone_name not in self.pumps:
            return False
            
        pump = self.pumps[zone_name]
        
        # High moisture protection: lockout if soil is already saturated (> 78%)
        if soil_moisture is not None and soil_moisture > 78.0:
            add_notification(
                "IRRIGATION", "WARNING",
                f"Pump Start Blocked: {zone_name}",
                f"Soil moisture is already {soil_moisture}%. Prevented waterlogging.",
                zone=zone_name, db_path=self.db_path
            )
            return False
            
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        pump["status"] = "ON"
        pump["started_at"] = now_str
        pump["duration_seconds"] = 0
        
        # Sync with Digital Twin
        update_digital_twin_state(zone_name, {
            "pump_status": "ON",
            "irrigation_status": f"IRRIGATING ({mode})"
        }, db_path=self.db_path)
        
        # Log action
        log_irrigation_action({
            "timestamp": now_str,
            "zone": zone_name,
            "action": "START",
            "mode": mode,
            "duration_seconds": 0,
            "soil_moisture_before": soil_moisture,
            "soil_moisture_after": soil_moisture,
            "water_consumed_liters": 0.0,
            "triggered_by": mode,
            "notes": notes or f"Pump activated in {mode} mode"
        }, db_path=self.db_path)
        
        add_notification(
            "IRRIGATION", "INFO",
            f"Pump Started: {zone_name}",
            f"Water pump running in {mode} mode. Flow rate: {pump['flow_rate_lpm']} L/min.",
            zone=zone_name, db_path=self.db_path
        )
        return True

    def stop_pump(self, zone_name, soil_moisture=None, reason="Manual Stop"):
        """Deactivates a running pump and computes total water consumed."""
        if zone_name not in self.pumps:
            return False
            
        pump = self.pumps[zone_name]
        if pump["status"] == "OFF":
            return True
            
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        pump["status"] = "OFF"
        
        # Water calculation: liters = minutes * flow_rate
        duration_min = max(0.1, pump["duration_seconds"] / 60.0)
        water_used = round(duration_min * pump["flow_rate_lpm"], 1)
        pump["water_liters_total"] += water_used
        
        # Sync with Digital Twin
        update_digital_twin_state(zone_name, {
            "pump_status": "OFF",
            "irrigation_status": "IDLE"
        }, db_path=self.db_path)
        
        # Log action
        log_irrigation_action({
            "timestamp": now_str,
            "zone": zone_name,
            "action": "STOP",
            "mode": pump["mode"],
            "duration_seconds": pump["duration_seconds"],
            "soil_moisture_after": soil_moisture,
            "water_consumed_liters": water_used,
            "triggered_by": reason,
            "notes": f"Pump halted. Reason: {reason}. Water dispensed: {water_used} Liters."
        }, db_path=self.db_path)
        
        add_notification(
            "IRRIGATION", "INFO",
            f"Pump Stopped: {zone_name}",
            f"Irrigation stopped ({reason}). Dispensed {water_used} L over {pump['duration_seconds']}s.",
            zone=zone_name, db_path=self.db_path
        )
        pump["duration_seconds"] = 0
        return True

    def emergency_stop_all(self, operator="Farm Operator"):
        """Global Emergency Stop halting all active pumps immediately."""
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        for zone_name, pump in self.pumps.items():
            if pump["status"] == "ON":
                self.stop_pump(zone_name, reason=f"EMERGENCY_STOP by {operator}")
            else:
                update_digital_twin_state(zone_name, {
                    "pump_status": "OFF",
                    "irrigation_status": "EMERGENCY_HALTED"
                }, db_path=self.db_path)
                
        log_system_event(
            "EMERGENCY_STOP",
            "ACTUATOR",
            f"Global Emergency Stop commanded by {operator}",
            user_or_system=operator,
            db_path=self.db_path
        )
        add_notification(
            "IRRIGATION", "CRITICAL",
            "GLOBAL EMERGENCY STOP TRIGGERED",
            f"All field actuators and irrigation pumps immediately locked down by {operator}.",
            db_path=self.db_path
        )
        return True

    def increment_pump_duration(self, seconds=5):
        """Called per simulation cycle to advance pump runtime and water accounting."""
        for zone_name, pump in self.pumps.items():
            if pump["status"] == "ON":
                pump["duration_seconds"] += seconds
