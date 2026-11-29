import unittest
import tempfile
import os
import plotly.graph_objects as go
from src.database import init_db
from src.digital_twin import AgriculturalDigitalTwin

class TestDigitalTwin(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.temp_dir.name, "test_dt.db")
        init_db(self.db_path)
        self.dt = AgriculturalDigitalTwin(db_path=self.db_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_state_synchronization(self):
        """Verifies digital twin state loads and synchronizes."""
        states = self.dt.get_synchronized_state()
        self.assertEqual(len(states), 3)
        zone_names = [s["zone_name"] for s in states]
        self.assertIn("Zone A (North Ridge)", zone_names)
        self.assertIn("Zone B (Center Canal)", zone_names)
        self.assertIn("Zone C (South Terrace)", zone_names)

    def test_telemetry_sync(self):
        """Tests updating digital twin from telemetry."""
        telemetry = {
            "ESP32-NODE-03": {
                "zone": "Zone C (South Terrace)",
                "temperature": 35.5,
                "humidity": 40.0,
                "soil_moisture": 36.5,
                "status": "ONLINE"
            }
        }
        self.dt.sync_from_telemetry(telemetry, active_pumps={"Zone C (South Terrace)": True})
        states = {s["zone_name"]: s for s in self.dt.get_synchronized_state()}
        zc = states["Zone C (South Terrace)"]
        self.assertEqual(zc["temperature"], 35.5)
        self.assertEqual(zc["soil_moisture"], 36.5)
        self.assertEqual(zc["pump_status"], "ON")
        self.assertEqual(zc["disease_risk"], "HIGH")

    def test_2d_map_generation(self):
        """Verifies 2D interactive spatial map builds without error."""
        fig = self.dt.create_interactive_2d_map()
        self.assertIsInstance(fig, go.Figure)
        self.assertGreater(len(fig.data), 0)

    def test_3d_terrain_generation(self):
        """Verifies 3D topographical terrain visualization builds without error."""
        fig = self.dt.create_interactive_3d_terrain()
        self.assertIsInstance(fig, go.Figure)
        self.assertGreater(len(fig.data), 0)

if __name__ == "__main__":
    unittest.main()
