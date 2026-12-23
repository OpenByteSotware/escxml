from pathlib import Path
import subprocess,sys
root=Path(__file__).resolve().parents[2] if 'converter/tests' in str(Path(__file__).resolve()) else Path('/mnt/data/work108')
cases=[('w3c_fix_test_adapt_423_parent','converter/tests/fixtures/stage148_test423_parent.scxml','stage148_test423_child','converter/tests/fixtures/stage148_test423_child.scxml'),('w3c_test423_parent','conformance/w3c/official/ecmascript/c423_parent.scxml','c423_child','conformance/w3c/official/ecmascript/c423_child.scxml'),('w3c_test422_parent','conformance/w3c/official/ecmascript/c422_parent.scxml','c422_child','conformance/w3c/official/ecmascript/c422_child.scxml'),('w3c521','conformance/w3c/mandatory/Auto/test521.scxml',None,None),('w3c500','conformance/w3c/mandatory/Auto/test500.scxml',None,None),('w3c501','conformance/w3c/mandatory/Auto/test501.scxml',None,None)]
for name,fixture,child,childpath in cases:
 if child and not (root/childpath).exists():print(name,'missing child',childpath);sys.exit(1)
 for n,p in ([(child,childpath)] if child else [])+[(name,fixture)]:
  r=subprocess.run([sys.executable,'converter/escxmlc.py',p,'--backend','cpp','--output','generated','--name',n,'--explicit-final','pass'],cwd=root,capture_output=True,text=True)
  if r.returncode:print(n,'CONVERSION FAIL',r.stderr);sys.exit(1)
 d=root/'generated'/name
 sources=['src/StateMachine.cpp',str(d/(name+'.cpp')),str(d/'main.cpp')]
 if child:sources.append(str(root/'generated'/child/(child+'.cpp')))
 b=subprocess.run(['g++','-std=c++17','-I','include',*sources,'-o',str(d/'check108')],cwd=root,capture_output=True,text=True)
 if b.returncode:print(name,'BUILD FAIL',b.stderr[:1000]);sys.exit(1)
 r=subprocess.run([str(d/'check108')],cwd=root,timeout=10)
 print(name,'exit',r.returncode,flush=True)
 if r.returncode:sys.exit(1)
