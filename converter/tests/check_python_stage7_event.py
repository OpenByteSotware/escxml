"""Stage 7 adapted W3C event-data regressions; run from repository root."""
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
CONFORMANCE = ROOT / 'conformance/w3c/adapted/ecmascript'
FIXTURES = ROOT / 'converter/tests/fixtures'
CASES = [(CONFORMANCE / f'test{n}.scxml', str(n)) for n in (318,319)]
CASES += [(FIXTURES / f'{name}.scxml', name) for name in (
    'cpp_stage1_pass_fail','cpp_stage2_parallel_pass_fail',
    'cpp_stage10_assign_pass_fail','cpp_stage11_numeric_pass_fail')]
with tempfile.TemporaryDirectory(prefix='escxml_py_stage7_') as tmp:
    for source,name in CASES:
        if not source.exists():
            raise SystemExit(f'Missing fixture: {source}')
        command=[sys.executable,str(ROOT/'converter/escxmlc.py'),str(source),
                 '--backend','python','--output',tmp,'--name',name,'--explicit-final','pass']
        subprocess.run(command,check=True,cwd=ROOT)
        subprocess.run([sys.executable,str(Path(tmp)/name/'main.py')],check=True,cwd=ROOT)
        print(name+': PASS')
subprocess.run([sys.executable,str(ROOT/'converter/tests/check_python_multimachine.py')],check=True,cwd=ROOT)
print('Stage 7: 6 fixtures + multi-machine PASS')
