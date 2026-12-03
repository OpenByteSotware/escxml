#!/usr/bin/env python3
import shutil,subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parents[2];out=root/'generated';bindir=root/'conformance/bin';bindir.mkdir(parents=True,exist_ok=True)
for test in ('test355','test576','test364','test375','test376','test377','test378','test372','test570','test415','test416','test396','test399','test412','test503','test387','test579','test580','test388','test403','test404','test405','test406','test411','test419','test407','test409','test413','test417','test504','test505','test506','test533','test144','test310','test318','test319'):
 src=root/'conformance/w3c/adapted/ecmascript'/(test+'.scxml')
 subprocess.run([sys.executable,str(root/'converter/escxmlc.py'),str(src),'--backend','c','-o',str(out),'--name',test],check=True)
 g=out/test;exe=bindir/test
 cmd=['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(root/'include'),'-I'+str(g),str(g/'main.c'),str(g/(test+'_machine.c')),str(root/'src/StateMachine.c'),str(root/'src/StateMachineEventQueue.c'),str(root/'src/AssertHandler.c'),'-lm','-o',str(exe)]
 subprocess.run(cmd,check=True)
