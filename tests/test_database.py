import os
import unittest
import tempfile
import json
from src.database import (
    init_db,
    save_observation,
    get_observations,
    get_thresholds,
    update_thresholds,
    save_sensor_reading,
    get_sensor_logs
)

class TestDatabase(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.temp_dir.name, "test_turmeric.db")
        init_db(self.db_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_database_initialization(self):
        """Verifies that database schema and baseline records initialize."""
        obs = get_observations(db_path=self.db_path)
        self.assertGreater(len(obs), 0, "Baseline observations should be seeded.")
        thresh = get_thresholds(db_path=self.db_path)
        self.assertIn("temp_min", thresh)
        self.assertIn("soil_moisture_min", thresh)

    def test_save_and_retrieve_observation(self):
        """Tests inserting a new observation and retrieving by zone filter."""
        new_obs = {
            "zone": "Zone A (North Ridge)",
            "image_filename": "test_leaf.jpg",
            "image_path": "dataset/Leaf Blotch/Leaf Blotch00001.JPG",
            "prediction": "Leaf Blotch",
            "confidence": 0.9989,
            "is_leaf_focused": True,
            "foliage_mass": 1.0,
            "rhizome_mass": 0.0,
            "all_probabilities": {"Leaf Blotch": 0.9989, "Healthy Leaf": 0.0011},
            "severity": "High",
            "status": "Active Fungal Lesions",
            "advisory": "Apply Copper Oxychloride",
            "notes": "Test unit observation"
        }
        obs_id = save_observation(new_obs, db_path=self.db_path)
        self.assertIsInstance(obs_id, int)
        
        # Retrieve by zone
        zone_a_records = get_observations(zone="Zone A (North Ridge)", db_path=self.db_path)
        self.assertTrue(any(r["id"] == obs_id for r in zone_a_records))
        retrieved = next(r for r in zone_a_records if r["id"] == obs_id)
        self.assertEqual(retrieved["prediction"], "Leaf Blotch")
        self.assertAlmostEqual(retrieved["confidence"], 0.9989, places=3)

    def test_threshold_updates(self):
        """Tests updating and reading environmental thresholds."""
        update_thresholds({"temp_max": 38.5, "soil_moisture_min": 50.0}, db_path=self.db_path)
        thresh = get_thresholds(db_path=self.db_path)
        self.assertEqual(thresh["temp_max"], 38.5)
        self.assertEqual(thresh["soil_moisture_min"], 50.0)

    def test_sensor_telemetry_logging(self):
        """Tests logging and retrieving simulated/live sensor telemetry."""
        sensor_data = {
            "zone": "Zone B (Center Canal)",
            "device_id": "ESP32-UNIT-TEST",
            "temperature": 29.5,
            "humidity": 78.0,
            "soil_moisture": 62.0,
            "is_simulated": True,
            "alert_triggered": None
        }
        save_sensor_reading(sensor_data, db_path=self.db_path)
        logs = get_sensor_logs(zone="Zone B (Center Canal)", db_path=self.db_path)
        self.assertTrue(any(l["device_id"] == "ESP32-UNIT-TEST" for l in logs))

if __name__ == "__main__":
    unittest.main()
