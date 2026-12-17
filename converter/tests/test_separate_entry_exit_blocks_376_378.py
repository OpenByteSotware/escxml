import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

class SeparateExecutableBlocks(unittest.TestCase):
    def test_generated_sibling_blocks(self):
        for number, callback in ((376, 'state_entry_0'), (378, 'state_exit_0')):
            with self.subTest(test=number), tempfile.TemporaryDirectory() as tmp:
                name = 'w3c_test%d_pass' % number
                subprocess.run([sys.executable, str(ROOT/'converter/escxmlc.py'),
                    str(ROOT/'conformance/w3c/mandatory/Auto'/('test%d.scxml'%number)),
                    '--backend', 'c', '-o', tmp, '--name', name], check=True,
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                generated = next(Path(tmp).rglob(name+'_machine.c')).read_text()
                self.assertIn('escx_block_end_', generated)
                self.assertIn('goto escx_block_end_', generated)
                self.assertIn(callback, generated)

if __name__ == '__main__':
    unittest.main()
