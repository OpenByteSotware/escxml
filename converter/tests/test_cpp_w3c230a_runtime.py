"""Official W3C 230a end-to-end C++17 regression and bounded function rejection."""
from pathlib import Path
import subprocess
import sys
import tempfile
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'converter'))
from escxml.function_lowering import parse_event_serializer

def main():
    fixture=ROOT/'conformance/w3c/mandatory/ManualAsAuto/test230a.scxml'
    with tempfile.TemporaryDirectory() as tmp:
        out=Path(tmp)
        name='w3c_mand_test230a'
        subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(fixture),'--backend','cpp','--output',str(out),'--name',name,'--explicit-final','pass'],check=True,cwd=ROOT)
        child=list(out.glob('ix_*/*.cpp'))
        child=[p for p in child if p.stem==p.parent.name]
        assert len(child)==1,child
        source=(out/name/(name+'.cpp')).read_text()
        child_source=child[0].read_text()
        assert 'serializeCurrentEvent' in source and 'sendValueToParent' in child_source
        exe=out/'test230a'
        subprocess.run(['g++','-std=c++17','-I'+str(ROOT/'include'),str(ROOT/'src/StateMachine.cpp'),str(out/name/'main.cpp'),str(out/name/(name+'.cpp')),str(child[0]),'-o',str(exe)],check=True,cwd=ROOT)
        run=subprocess.run([str(exe)],timeout=10,cwd=ROOT)
        assert run.returncode==0,run.returncode
    valid='function(ev) { var t=[]; t.push("name="+ev.name); return t.join(";"); }'
    assert parse_event_serializer('GetEventData',valid).fields==('name',)
    for invalid in ('function(ev) { while(true){} }','function(ev) { var t=[]; t.push("name="+ev.origin); return t.join(";"); }'):
        try: parse_event_serializer('GetEventData',invalid)
        except ValueError: pass
        else: raise AssertionError('unsupported function was accepted')
    print('official W3C 230a PASS, C++17 exit 0; bounded parser rejection PASS')
if __name__=='__main__': main()
