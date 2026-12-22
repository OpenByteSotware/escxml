from pathlib import Path
import subprocess,sys,zipfile,shutil
root=Path('/mnt/data/work105'); cases=[('stage125_w3c_history','converter/tests/fixtures/stage125_w3c_history.scxml'),('w3c533','conformance/w3c/mandatory/Auto/test533.scxml'),('w3c579','conformance/w3c/mandatory/Auto/test579.scxml'),('w3c580','conformance/w3c/mandatory/Auto/test580.scxml')]
for name,fixture in cases:
 a=subprocess.run([sys.executable,'converter/escxmlc.py',fixture,'--backend','cpp','--output','generated','--name',name,'--explicit-final','pass'],cwd=root,capture_output=True,text=True)
 if a.returncode: print(name,'CONVERT FAIL',a.stderr);sys.exit(1)
 d=root/'generated'/name
 b=subprocess.run(['g++','-std=c++17','-I','include','src/StateMachine.cpp',str(d/(name+'.cpp')),str(d/'main.cpp'),'-o',str(d/'run105')],cwd=root,capture_output=True,text=True)
 if b.returncode:print(name,'BUILD FAIL',b.stderr[:1000]);sys.exit(1)
 r=subprocess.run([str(d/'run105')],cwd=root,timeout=10)
 print(name,'exit',r.returncode,flush=True)
 if r.returncode:sys.exit(1)
shutil.copyfile(root/'converter/tests/fixtures/stage125_w3c_history.scxml','/mnt/data/cpp_stage125_history_pass_fail.scxml')
readme='ESCXML C++ shallow history restoration regression fix, baseline escxml 105.c.\nChange: shallow history restored child enters its default descendants; deep history keeps exact recorded configuration.\nC backend and converter unchanged.\nTests: stage125_w3c_history, W3C 533, 579, 580 compiled with g++ -std=c++17 and exit 0.\nWindows Visual Studio regression not locally run.\n'
with zipfile.ZipFile('/mnt/data/escxml-cpp-stage125-history-regression-fix.zip','w',zipfile.ZIP_DEFLATED) as z:
 z.write(root/'src/StateMachine.cpp','src/StateMachine.cpp')
 z.write(root/'converter/tests/fixtures/stage125_w3c_history.scxml','converter/tests/fixtures/stage125_w3c_history.scxml')
 z.writestr('README.txt',readme)
 z.write('/mnt/data/check105.py','converter/tests/check_cpp_stage125_history.py')
