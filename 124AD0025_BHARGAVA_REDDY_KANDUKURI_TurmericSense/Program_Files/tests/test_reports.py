import unittest
from src.database import get_observations, init_db
from src.reports import generate_csv_report, generate_pdf_report

class TestReports(unittest.TestCase):
    def setUp(self):
        init_db()
        self.observations = get_observations(limit=10)

    def test_csv_generation(self):
        """Verifies CSV generation format and headers."""
        csv_text = generate_csv_report(self.observations)
        self.assertIn("Timestamp", csv_text)
        self.assertIn("Field Zone", csv_text)
        self.assertIn("Diagnosis", csv_text)
        self.assertIn("Confidence Score", csv_text)
        self.assertGreater(len(csv_text.splitlines()), 1)

    def test_pdf_generation(self):
        """Verifies PDF document creation with ReportLab."""
        pdf_bytes = generate_pdf_report(self.observations, active_zone="Zone A (North Ridge)")
        self.assertIsInstance(pdf_bytes, bytes)
        self.assertGreater(len(pdf_bytes), 1000)
        # Check standard PDF magic bytes
        self.assertTrue(pdf_bytes.startswith(b"%PDF-"))

if __name__ == "__main__":
    unittest.main()
