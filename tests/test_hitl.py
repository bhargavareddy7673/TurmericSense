import unittest
import tempfile
import os
from src.database import init_db, get_human_approvals
from src.hitl import HITLDecisionSupport
from src.irrigation import SmartIrrigationController

class TestHITL(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.temp_dir.name, "test_hitl.db")
        init_db(self.db_path)
        self.hitl = HITLDecisionSupport(db_path=self.db_path)
        self.irrig = SmartIrrigationController(db_path=self.db_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_proposal_generation_on_deficit(self):
        """Verifies recommendation created when soil moisture is low."""
        telemetry = {
            "ESP32-NODE-03": {
                "zone": "Zone C (South Terrace)",
                "temperature": 34.0,
                "humidity": 45.0,
                "soil_moisture": 38.0
            }
        }
        proposals = self.hitl.analyze_field_for_proposals(telemetry)
        self.assertGreater(len(proposals), 0)
        
        pending = get_human_approvals(status="PENDING", db_path=self.db_path)
        target = next((p for p in pending if p["zone"] == "Zone C (South Terrace)"), None)
        self.assertIsNotNone(target)
        self.assertEqual(target["recommendation_type"], "IRRIGATION")

    def test_approval_execution(self):
        """Verifies farmer approval triggers actuator pump."""
        telemetry = {
            "ESP32-NODE-01": {
                "zone": "Zone A (North Ridge)",
                "temperature": 32.0,
                "humidity": 50.0,
                "soil_moisture": 40.0
            }
        }
        props = self.hitl.analyze_field_for_proposals(telemetry)
        app_id = props[0]
        
        ok, msg = self.hitl.execute_approval(app_id, irrigation_controller=self.irrig, operator="Agronomist Alice")
        self.assertTrue(ok)
        self.assertEqual(self.irrig.pumps["Zone A (North Ridge)"]["status"], "ON")
        self.assertEqual(self.irrig.pumps["Zone A (North Ridge)"]["mode"], "HUMAN_APPROVAL")

    def test_rejection_execution(self):
        """Verifies farmer rejection prevents pump actuation."""
        telemetry = {
            "ESP32-NODE-02": {
                "zone": "Zone B (Center Canal)",
                "temperature": 30.0,
                "humidity": 55.0,
                "soil_moisture": 42.0
            }
        }
        props = self.hitl.analyze_field_for_proposals(telemetry)
        app_id = props[0]
        
        ok, msg = self.hitl.execute_rejection(app_id, operator="Agronomist Bob", reason="Rain expected within 2 hours")
        self.assertTrue(ok)
        self.assertEqual(self.irrig.pumps["Zone B (Center Canal)"]["status"], "OFF")

if __name__ == "__main__":
    unittest.main()
