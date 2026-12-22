import subprocess,pathlib
root=pathlib.Path(__file__).resolve().parents[2]; fs=[root/'converter/tests/fixtures/stage13_foreach_pass_fail.scxml']+sorted((root/'converter/tests/fixtures/foreach').glob('test_*.scxml'))
for f in fs:
 name='fx_'+f.stem
 a=subprocess.run(['python','converter/escxmlc.py',str(f),'--backend','cpp','--output','generated','--name',name,'--explicit-final','pass'],cwd=root,capture_output=True,text=True)
 if a.returncode:print(name,'CONVERT FAIL',a.stderr.strip());continue
 g=root/'generated'/name
 b=subprocess.run(['g++','-std=c++17','-Iinclude',str(g/'main.cpp'),str(g/(name+'.cpp')),'src/StateMachine.cpp','-o',str(root/'one')],cwd=root,capture_output=True,text=True)
 if b.returncode:print(name,'BUILD FAIL',b.stderr[-500:]);continue
 c=subprocess.run([str(root/'one')],cwd=root,capture_output=True,text=True)
 print(name,'EXIT',c.returncode,flush=True)
