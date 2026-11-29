"""
TurmericSense - Human-in-the-Loop (HITL) Decision Support Subsystem
Industry 4.0 Agronomic Decision Governance
"""

import os
import json
from datetime import datetime
from src.database import (
    create_human_approval,
    get_human_approvals,
    decide_human_approval,
    add_notification,
    log_system_event,
    get_thresholds,
    update_digital_twin_state
)

class HITLDecisionSupport:
    """
    Intelligent Decision Support System with Human Oversight.
    Generates agronomic recommendations from sensor anomalies and AI disease predictions,
    requiring explicit farmer validation before actuator execution.
    """
    
    def __init__(self, db_path=None):
        self.db_path = db_path

    def analyze_field_for_proposals(self, telemetry_data, disease_observations=None):
        """
        Inspects live field telemetry and recent disease diagnoses.
        Submits actionable recommendations to the farmer approval queue.
        """
        thresholds = get_thresholds(db_path=self.db_path)
        proposals_created = []
        
        # 1. Soil Moisture Deficit -> Irrigation Proposal
        for node_id, data in telemetry_data.items():
            zone = data["zone"]
            moist = data.get("soil_moisture", 60.0)
            temp = data.get("temperature", 28.0)
            
            if moist < thresholds.get("irrigation_start_moisture", 45.0):
                est_water = round(12 * 15.0, 0) # 12 min * 15 LPM
                proposal = {
                    "zone": zone,
                    "recommendation_type": "IRRIGATION",
                    "recommendation_text": f"Authorize 12-min Drip Irrigation in {zone} (~{est_water} Liters)",
                    "reason": (
                        f"Soil moisture has declined to {moist}% (Critical threshold: {thresholds.get('irrigation_start_moisture', 45.0)}%). "
                        f"Ambient canopy temperature is {temp}°C, creating high evapotranspiration stress."
                    ),
                    "environmental_context": {
                        "soil_moisture": moist,
                        "temperature": temp,
                        "humidity": data.get("humidity", 70.0),
                        "node_id": node_id
                    }
                }
                app_id = create_human_approval(proposal, db_path=self.db_path)
                proposals_created.append(app_id)
                
            elif moist > thresholds.get("soil_moisture_max", 80.0):
                proposal = {
                    "zone": zone,
                    "recommendation_type": "DRAINAGE",
                    "recommendation_text": f"Open Furrow Drainage in {zone} to Avert Waterlogging",
                    "reason": f"Soil moisture at {moist}% exceeds 80% safe aeration threshold. Prolonged saturation promotes Pythium soft rot.",
                    "environmental_context": {
                        "soil_moisture": moist,
                        "temperature": temp
                    }
                }
                app_id = create_human_approval(proposal, db_path=self.db_path)
                proposals_created.append(app_id)

        # 2. Disease Observation -> Spray & Agronomic Treatment Proposal
        if disease_observations:
            for obs in disease_observations:
                pred = obs.get("prediction", "")
                conf = obs.get("confidence", 0.0)
                zone = obs.get("zone", "Zone A (North Ridge)")
                
                if "Leaf Blotch" in pred and conf > 0.85:
                    proposal = {
                        "zone": zone,
                        "recommendation_type": "FUNGICIDE_SPRAY",
                        "recommendation_text": f"Apply Copper Oxychloride (0.25% / 2.5g/L) spray in {zone}",
                        "reason": f"MobileNetV2 identified Taphrina maculans (Leaf Blotch) with {conf*100:.1f}% confidence. Pruning and prophylactic fungicide recommended.",
                        "environmental_context": {
                            "prediction": pred,
                            "confidence": conf,
                            "severity": obs.get("severity", "High")
                        }
                    }
                    app_id = create_human_approval(proposal, db_path=self.db_path)
                    proposals_created.append(app_id)
                    
        return proposals_created

    def execute_approval(self, approval_id, irrigation_controller=None, operator="Lead Agronomist", notes=None):
        """
        Executes farmer approval:
        If recommendation is IRRIGATION, starts the simulated water pump.
        """
        approvals = get_human_approvals(db_path=self.db_path)
        target = next((a for a in approvals if a["id"] == approval_id), None)
        
        if not target:
            return False, "Approval ID not found"
        if target["status"] != "PENDING":
            return False, f"Approval already decided as {target['status']}"
            
        zone = target["zone"]
        rec_type = target["recommendation_type"]
        
        # Mark approved in database
        decide_human_approval(
            approval_id=approval_id,
            decision="APPROVED",
            decided_by=operator,
            action_notes=notes or f"Farmer approved {rec_type} command.",
            db_path=self.db_path
        )
        
        # If irrigation was approved, actuate the pump
        if rec_type == "IRRIGATION" and irrigation_controller:
            if zone in irrigation_controller.pumps:
                irrigation_controller.pumps[zone]["mode"] = "HUMAN_APPROVAL"
            irrigation_controller.start_pump(
                zone_name=zone,
                mode="HUMAN_APPROVAL",
                notes=f"Actuated following farmer approval #{approval_id} by {operator}"
            )
            
        update_digital_twin_state(zone, {
            "irrigation_status": f"APPROVED ({rec_type})"
        }, db_path=self.db_path)
        
        return True, f"Approval #{approval_id} successfully executed by {operator}"

    def execute_rejection(self, approval_id, operator="Lead Agronomist", reason="Farmer rejected proposal"):
        """
        Executes farmer rejection:
        Records rejection audit trail and prevents automatic actuator action.
        """
        approvals = get_human_approvals(db_path=self.db_path)
        target = next((a for a in approvals if a["id"] == approval_id), None)
        
        if not target:
            return False, "Approval ID not found"
        if target["status"] != "PENDING":
            return False, f"Approval already decided as {target['status']}"
            
        decide_human_approval(
            approval_id=approval_id,
            decision="REJECTED",
            decided_by=operator,
            action_notes=reason,
            db_path=self.db_path
        )
        
        update_digital_twin_state(target["zone"], {
            "irrigation_status": "PROPOSAL_REJECTED"
        }, db_path=self.db_path)
        
        return True, f"Approval #{approval_id} rejected. No automated action taken."
