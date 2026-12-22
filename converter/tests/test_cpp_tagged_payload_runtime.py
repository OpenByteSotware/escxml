"""C++17 end-to-end tagged event payload regression."""
from pathlib import Path
import subprocess
import tempfile
import sys
ROOT=Path(__file__).resolve().parents[2]
for fixture in ('tagged_condition_pass_fail','event_payload_tagged','coercion_pass_fail','tagged_event_assignment_pass_fail'):
    with tempfile.TemporaryDirectory() as tmp:
        name='cpp_'+fixture
        subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'converter/tests/fixtures'/(fixture+'.scxml')),'--backend','cpp','--output',tmp,'--name',name,'--explicit-final','pass'],check=True,cwd=ROOT)
        g=Path(tmp)/name
        exe=Path(tmp)/'test_exe'
        subprocess.run(['g++','-std=c++17','-I'+str(ROOT/'include'),str(g/'main.cpp'),str(g/(name+'.cpp')),str(ROOT/'src/StateMachine.cpp'),'-o',str(exe)],check=True,cwd=ROOT)
        result=subprocess.run([str(exe)],cwd=ROOT)
        if result.returncode: raise SystemExit('%s exited %d'%(fixture,result.returncode))
        print(fixture,'PASS exit 0')
