from pathlib import Path
import subprocess,sys
root=Path(__file__).resolve().parents[0]
if not (root/'converter/escxmlc.py').exists():
 root=Path('/mnt/data/work107')
cases=[('w3c'+str(n),f'conformance/w3c/mandatory/Auto/test{n}.scxml') for n in (500,501,503,504,505,506,521,525,527,528,533,579,580)]
cases.append(('stage125_w3c_history','converter/tests/fixtures/stage125_w3c_history.scxml'))
for name,fixture in cases:
 a=subprocess.run([sys.executable,'converter/escxmlc.py',fixture,'--backend','cpp','--output','generated','--name',name,'--explicit-final','pass'],cwd=root,capture_output=True,text=True)
 if a.returncode: print(name,'CONVERSION FAIL',a.stderr,flush=True);sys.exit(1)
 d=root/'generated'/name
 b=subprocess.run(['g++','-std=c++17','-I','include','src/StateMachine.cpp',str(d/(name+'.cpp')),str(d/'main.cpp'),'-o',str(d/'run107')],cwd=root,capture_output=True,text=True)
 if b.returncode:print(name,'BUILD FAIL',b.stderr[:1800],flush=True);sys.exit(1)
 try:r=subprocess.run([str(d/'run107')],cwd=root,timeout=10,capture_output=True,text=True)
 except subprocess.TimeoutExpired:print(name,'TIMEOUT',flush=True);sys.exit(1)
 print(name,'exit',r.returncode,flush=True)
 if r.returncode:print(r.stdout,r.stderr);sys.exit(1)
