import ast
import unittest
from pr_reviewer.ast_analyzer import build_docstring

class AstAnalyzerTests(unittest.TestCase):
    def test_docstring_includes_arguments(self):
        node = ast.parse("def add(a, b):\n    return a + b").body[0]
        result = build_docstring(node)
        self.assertIn("a: Description", result)
        self.assertIn("b: Description", result)

if __name__ == "__main__":
    unittest.main()
