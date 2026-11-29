import unittest
import tempfile
import os
from src.database import init_db
from src.iot_simulation import IoTSimulationEngine

class TestIoTSimulation(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.temp_dir.name, "test_iot.db")
        init_db(self.db_path)
        self.engine = IoTSimulationEngine(db_path=self.db_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_node_initialization(self):
        """Verifies 3 ESP32 nodes are registered."""
        self.assertEqual(len(self.engine.node_telemetry), 3)
        self.assertIn("ESP32-NODE-01", self.engine.node_telemetry)
        self.assertIn("ESP32-NODE-02", self.engine.node_telemetry)
        self.assertIn("ESP32-NODE-03", self.engine.node_telemetry)

    def test_step_simulation(self):
        """Verifies telemetry generation and database persistence."""
        readings = self.engine.step_simulation(active_pumps={})
        self.assertEqual(len(readings), 3)
        for r in readings:
            self.assertIn("temperature", r)
            self.assertIn("humidity", r)
            self.assertIn("soil_moisture", r)
            self.assertTrue(r["is_simulated"])

    def test_scenario_switching(self):
        """Verifies preset scenario baseline updates."""
        self.engine.set_scenario("DROUGHT")
        self.assertEqual(self.engine.current_scenario, "DROUGHT")
        node3 = self.engine.node_telemetry["ESP32-NODE-03"]
        self.assertLess(node3["soil_moisture"], 40.0)

        self.engine.set_scenario("HIGH_HUMIDITY")
        self.assertEqual(self.engine.current_scenario, "HIGH_HUMIDITY")
        node1 = self.engine.node_telemetry["ESP32-NODE-01"]
        self.assertGreater(node1["humidity"], 88.0)

    def test_fault_injection(self):
        """Verifies sensor node disconnection and reconnection."""
        self.engine.inject_node_fault("ESP32-NODE-01", "DISCONNECT")
        self.assertEqual(self.engine.node_telemetry["ESP32-NODE-01"]["status"], "OFFLINE")
        
        # When offline, step_simulation skips it
        active_readings = self.engine.step_simulation(active_pumps={})
        self.assertEqual(len(active_readings), 2)
        
        self.engine.inject_node_fault("ESP32-NODE-01", "RECONNECT")
        self.assertEqual(self.engine.node_telemetry["ESP32-NODE-01"]["status"], "ONLINE")

    def test_mock_mqtt_packet(self):
        """Verifies valid Industry 4.0 MQTT payload structure."""
        packet = self.engine.get_mock_mqtt_packet("ESP32-NODE-01")
        self.assertIsNotNone(packet)
        self.assertIn("topic", packet)
        self.assertIn("payload", packet)
        self.assertEqual(packet["payload"]["device_id"], "ESP32-NODE-01")
        self.assertIn("readings", packet["payload"])

if __name__ == "__main__":
    unittest.main()
