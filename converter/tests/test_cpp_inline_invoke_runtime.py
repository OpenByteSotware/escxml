"""End-to-end C++17 inline invoke tests; compile generated parent and children."""
from pathlib import Path
import subprocess
import tempfile
import sys
ROOT=Path(__file__).resolve().parents[2]
CASES=[('test230a-child-timer-pass-fail','cpp_inline_timer'),('invoke_external_autoforward_pass_fail','cpp_inline_autoforward'),('inline_invoke_pass_fail','cpp_inline_simple')]
for fixture,name in CASES:
    with tempfile.TemporaryDirectory() as temp:
        out=Path(temp)
        subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'converter/tests/fixtures'/(fixture+'.scxml')),'--backend','cpp','--output',str(out),'--name',name,'--explicit-final','pass'],cwd=ROOT,check=True)
        generated=out/name
        child_sources=[p for p in out.glob('ix_*/*.cpp') if p.stem==p.parent.name]
        if len(child_sources)!=1: raise SystemExit('expected one inline child: '+fixture)
        exe=out/'machine'
        subprocess.run(['g++','-std=c++17','-I'+str(ROOT/'include'),str(generated/'main.cpp'),str(generated/(name+'.cpp')),str(child_sources[0]),str(ROOT/'src/StateMachine.cpp'),'-o',str(exe)],cwd=ROOT,check=True)
        run=subprocess.run([str(exe)],cwd=ROOT,timeout=10)
        if run.returncode: raise SystemExit('%s exited %d'%(fixture,run.returncode))
        print(fixture,'PASS exit 0')
