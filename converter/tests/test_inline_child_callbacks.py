"""Regression: generated inline children initialize optional callbacks."""
from pathlib import Path
import unittest


class InlineChildCallbacksTest(unittest.TestCase):
    def test_optional_callbacks_initialized_before_child_start(self):
        backend = Path(__file__).resolve().parents[1] / "escxml" / "backends" / "c.py"
        text = backend.read_text(encoding="utf-8")
        marker = "c->condition=0;c->execute=0;c->log=0;r=%s_initialize("
        self.assertIn(marker, text)


if __name__ == "__main__":
    unittest.main()
