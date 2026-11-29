import unittest
import tempfile
import os
from src.database import init_db
from src.irrigation import SmartIrrigationController

class TestSmartIrrigation(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.temp_dir.name, "test_irrig.db")
        init_db(self.db_path)
        self.controller = SmartIrrigationController(db_path=self.db_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_pumps_initialization(self):
        """Verifies 3 pumps initialized in OFF state."""
        self.assertEqual(len(self.controller.pumps), 3)
        for p in self.controller.pumps.values():
            self.assertEqual(p["status"], "OFF")
            self.assertEqual(p["mode"], "AUTOMATIC")

    def test_automatic_start_on_deficit(self):
        """Tests automatic pump activation when soil moisture < 45%."""
        decision = self.controller.evaluate_zone_rules("Zone C (South Terrace)", current_moisture=41.0)
        self.assertEqual(decision, "AUTO_STARTED")
        self.assertEqual(self.controller.pumps["Zone C (South Terrace)"]["status"], "ON")

    def test_automatic_stop_at_target(self):
        """Tests automatic pump halt when target moisture 70% reached."""
        self.controller.start_pump("Zone C (South Terrace)", mode="AUTOMATIC", soil_moisture=41.0)
        decision = self.controller.evaluate_zone_rules("Zone C (South Terrace)", current_moisture=70.5)
        self.assertEqual(decision, "AUTO_STOPPED_TARGET")
        self.assertEqual(self.controller.pumps["Zone C (South Terrace)"]["status"], "OFF")

    def test_high_moisture_lockout(self):
        """Tests over-watering protection lockout if soil moisture > 78%."""
        started = self.controller.start_pump("Zone A (North Ridge)", mode="MANUAL", soil_moisture=82.0)
        self.assertFalse(started, "Pump should not start if soil is already saturated.")
        self.assertEqual(self.controller.pumps["Zone A (North Ridge)"]["status"], "OFF")

    def test_emergency_stop_all(self):
        """Tests global emergency stop halts all running pumps."""
        self.controller.start_pump("Zone A (North Ridge)", mode="MANUAL", soil_moisture=50.0)
        self.controller.start_pump("Zone B (Center Canal)", mode="MANUAL", soil_moisture=50.0)
        self.assertEqual(self.controller.pumps["Zone A (North Ridge)"]["status"], "ON")
        self.assertEqual(self.controller.pumps["Zone B (Center Canal)"]["status"], "ON")
        
        self.controller.emergency_stop_all(operator="Safety Tester")
        self.assertEqual(self.controller.pumps["Zone A (North Ridge)"]["status"], "OFF")
        self.assertEqual(self.controller.pumps["Zone B (Center Canal)"]["status"], "OFF")

    def test_sensor_fault_lockout(self):
        """Tests safety shutdown when sensor is OFFLINE."""
        self.controller.start_pump("Zone A (North Ridge)", mode="AUTOMATIC", soil_moisture=42.0)
        decision = self.controller.evaluate_zone_rules("Zone A (North Ridge)", current_moisture=None, sensor_status="OFFLINE")
        self.assertEqual(decision, "SAFETY_LOCKOUT")
        self.assertEqual(self.controller.pumps["Zone A (North Ridge)"]["status"], "OFF")

if __name__ == "__main__":
    unittest.main()
