import os
os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
import unittest
import tensorflow as tf
try:
    tf.config.set_visible_devices([], 'GPU')
except Exception:
    pass

from src.predict import TurmericPredictor

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class TestInference(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        model_path = os.path.join(PROJECT_ROOT, "models", "best_mobilenetv2.keras")
        cls.predictor = TurmericPredictor(model_path=model_path)

    def test_model_loaded(self):
        """Verifies predictor initialization and class mappings."""
        self.assertIsNotNone(self.predictor.model)
        self.assertEqual(len(self.predictor.idx_to_class), 5)
        self.assertIn("Leaf Blotch", self.predictor.class_to_idx)
        self.assertIn("Healthy Leaf", self.predictor.class_to_idx)

    def test_leaf_blotch_prediction(self):
        """Tests inference on an actual Leaf Blotch sample."""
        sample_path = os.path.join(PROJECT_ROOT, "dataset", "Leaf Blotch", "Leaf Blotch00001.JPG")
        res = self.predictor.predict(sample_path, leaf_only_mode=True)
        self.assertEqual(res["top_prediction"], "Leaf Blotch")
        self.assertGreater(res["confidence"], 0.90)
        self.assertEqual(res["organ"], "Leaf")
        
        # Test leaf-only workflow outputs
        lw = res["leaf_workflow"]
        self.assertEqual(lw["top_leaf_class"], "Leaf Blotch")
        self.assertTrue(lw["is_reliable"])
        self.assertGreaterEqual(lw["leaf_mass"], 0.60)

    def test_healthy_leaf_prediction(self):
        """Tests inference on an actual Healthy Leaf sample."""
        sample_path = os.path.join(PROJECT_ROOT, "dataset", "Healthy Leaf", "Healthy Leaf00001.JPG")
        res = self.predictor.predict(sample_path, leaf_only_mode=True)
        self.assertEqual(res["top_prediction"], "Healthy Leaf")
        self.assertGreater(res["confidence"], 0.95)

    def test_rhizome_root_detection(self):
        """Tests inference on a subterranean rhizome sample and verifies organ mass."""
        sample_path = os.path.join(PROJECT_ROOT, "dataset", "Rhizome Healthy Root", "Rhizome Healthy Root00005.JPG")
        res = self.predictor.predict(sample_path, leaf_only_mode=True)
        self.assertEqual(res["organ"], "Rhizome")
        self.assertGreater(res["organ_masses"]["Rhizome"], 0.50)
        # Should raise organ reliability warning in leaf-only mode
        self.assertFalse(res["leaf_workflow"]["is_reliable"])
        self.assertGreater(len(res["leaf_workflow"]["warnings"]), 0)

    def test_invalid_image_error_handling(self):
        """Verifies error handling for missing file."""
        with self.assertRaises(FileNotFoundError):
            self.predictor.predict("non_existent_image.jpg")

if __name__ == "__main__":
    unittest.main()
