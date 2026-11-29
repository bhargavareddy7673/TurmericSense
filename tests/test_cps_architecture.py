import unittest
import tempfile
import os
import plotly.graph_objects as go
from src.database import init_db
from src.iot_simulation import IoTSimulationEngine
from src.irrigation import SmartIrrigationController
from src.hitl import HITLDecisionSupport
from src.digital_twin import AgriculturalDigitalTwin
from src.cps_architecture import CyberPhysicalSystemCoordinator

class TestCPSArchitecture(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.temp_dir.name, "test_cps.db")
        init_db(self.db_path)
        self.iot = IoTSimulationEngine(db_path=self.db_path)
        self.irrig = SmartIrrigationController(db_path=self.db_path)
        self.hitl = HITLDecisionSupport(db_path=self.db_path)
        self.dt = AgriculturalDigitalTwin(db_path=self.db_path)
        self.cps = CyberPhysicalSystemCoordinator(db_path=self.db_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_cps_feedback_loop_cycle(self):
        """Verifies execution of the entire synchronized feedback loop."""
        res = self.cps.run_cycle(self.iot, self.irrig, self.hitl, self.dt)
        self.assertIn("timestamp", res)
        self.assertEqual(res["nodes_active"], 3)
        self.assertIn("pumps_running", res)

    def test_architecture_diagram_render(self):
        """Verifies interactive CPS data-flow diagram rendering."""
        fig = self.cps.render_architecture_diagram()
        self.assertIsInstance(fig, go.Figure)
        self.assertGreater(len(fig.data), 0)

    def test_industry_40_concepts_completeness(self):
        """Verifies all required Industry 4.0 concepts are documented with implementation details."""
        concepts = self.cps.INDUSTRY_40_CONCEPTS
        self.assertGreaterEqual(len(concepts), 10)
        required_keys = ["concept", "definition", "implementation", "module", "inputs", "processing", "outputs", "benefits"]
        for c in concepts:
            for k in required_keys:
                self.assertIn(k, c)
                self.assertGreater(len(c[k]), 0)

if __name__ == "__main__":
    unittest.main()
