import unittest
from pr_reviewer.edge_cases import suggest_edge_cases

class EdgeCaseTests(unittest.TestCase):
    def test_division_suggests_zero_divisor(self):
        info = {"name": "divide", "args": ["a", "b"]}
        suggestions = suggest_edge_cases(info, "return a / b")
        self.assertTrue(any("zero" in x.lower() for x in suggestions))

if __name__ == "__main__":
    unittest.main()
