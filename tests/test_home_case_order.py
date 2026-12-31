"""Selected Home evidence appears before general navigation and editorial."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class HomeCaseOrderTests(unittest.TestCase):
    def test_proof_is_prominent_and_not_buried_in_activity_counts(self):
        home = (ROOT / "src/page_home.py").read_text(encoding="utf-8")
        evidence = (ROOT / "src/portfolio_operating_evidence.py").read_text(encoding="utf-8")
        self.assertLess(home.index("{home_evidence()}"), home.index("{_leadership_scope()}"))
        self.assertLess(home.index("{home_evidence()}"), home.index("{home_featured_article(instant=True)}"))
        self.assertNotIn("{home_whats_new()}", home)
        self.assertLess(evidence.index("What can a product owner trust?"),
                        evidence.index("Who owns delivery?"))
        self.assertIn("tested prototype", evidence)
        self.assertIn("human review", evidence)
        self.assertNotIn("rolled out to all", evidence)
        self.assertNotIn("verified ROI", evidence.lower())


if __name__ == "__main__":
    unittest.main()
