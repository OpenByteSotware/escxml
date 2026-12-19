import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

class ParallelCrossRegion(unittest.TestCase):
    def test_generated_entry_plan_preserves_parallel_regions(self):
        root = Path(__file__).resolve().parents[2]
        fixture = Path(__file__).parent / 'fixtures' / 'parallel_cross_region_pass_fail.scxml'
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([sys.executable, str(root/'converter/escxmlc.py'), str(fixture), '--backend', 'c', '-o', tmp, '--name', 'parallel_cross_region_pass_fail', '--explicit-final', 'pass'], check=True)
            source = (Path(tmp)/fixture.stem/'parallel_cross_region_pass_fail_machine.c').read_text()
            self.assertIn('parallel_cross_region_pass_fail_plans', source)
            self.assertIn('parallel_cross_region_pass_fail_plan_states', source)
            self.assertIn('parallel_cross_region_pass_fail_transitions', source)

if __name__ == '__main__':
    unittest.main()
