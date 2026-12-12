"""Ensure invoked-machine IDs are resolved by name, never copied numerically."""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
FIXTURE=ROOT/'converter/tests/fixtures/test230a_official.scxml'
class InvokeEventNameMapping230a(unittest.TestCase):
    def test_generated_parent_child_ids_match_names(self):
        with tempfile.TemporaryDirectory() as directory:
            result=subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(FIXTURE),'--backend','c','-o',directory,'--name','w3c_mand_test230a','--explicit-final','pass'],capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            files=list(Path(directory).rglob('*_generated.ir.json'))
            parent=next(p for p in files if p.parent.name==FIXTURE.stem)
            child=next(p for p in files if p!=parent)
            parent_events=json.loads(parent.read_text())['events']
            child_events=json.loads(child.read_text())['events']
            parent_by_name={e['name']:e['id'] for e in parent_events}
            child_by_name={e['name']:e['id'] for e in child_events}
            code=next(parent.parent.glob('*_machine.c')).read_text()
            match=re.search(r'invoke_event_map_0\[\d+\]\s*=\s*\{([^}]+)\}',code)
            self.assertIsNotNone(match)
            ids=[int(n) for n in re.findall(r'(\d+)U',match.group(1))]
            for name in ('childToParent','timeout','validateEvent'):
                self.assertEqual(ids[parent_by_name[name]],child_by_name[name],name)
            self.assertEqual(ids[parent_by_name['childToParent']],1)
            self.assertEqual(ids[parent_by_name['timeout']],2)
            self.assertNotEqual(parent_by_name['childToParent'],child_by_name['childToParent'])
if __name__=='__main__':unittest.main()
