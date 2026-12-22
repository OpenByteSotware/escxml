"""C++ external-call lowering, nested evaluation, and host callback regression."""
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest
ROOT=pathlib.Path(__file__).resolve().parents[2]
FIXTURES=('stage144_external','01_number','02_boolean','03_string','04_mixed','05_nested','06_context')
class CppExternalCalls(unittest.TestCase):
    def test_conversion_and_host_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            for f in FIXTURES:
                name='ext_'+f
                subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'converter/tests/fixtures'/(f+'.scxml')),'--backend','cpp','--output',tmp,'--name',name,'--explicit-final','pass'],check=True,capture_output=True)
            if not shutil.which('g++'): self.skipTest('g++ unavailable')
            for f in ('stage144_external','05_nested'):
                name='ext_'+f
                g=pathlib.Path(tmp)/name
                main=pathlib.Path(tmp)/(name+'_host.cpp')
                main.write_text('''#include "'''+name+'''.hpp"
#include <string>
#include <vector>
int main() {
 auto m=generated::make_'''+name+'''();
 m.setExternalFunction([](const std::string& n,const std::vector<escxml::Value>& a)->escxml::Value {
   if(n=="ESCX_EXT_double" && a.size()==1) return escxml::Value::numberValue(a[0].number*2);
   if(n=="ESCX_EXTV_add" && a.size()==2) return escxml::Value::numberValue(a[0].number+a[1].number);
   if(n=="ESCX_EXTV_multiply" && a.size()==2) return escxml::Value::numberValue(a[0].number*a[1].number);
   return escxml::Value::undefinedValue();
 });
 if(m.initialize()!=escxml::Status::processed) return 2;
 return m.isFinished() && m.finalState()=="pass" ? 0 : 1;
}
''')
                exe=pathlib.Path(tmp)/(name+'.exe')
                subprocess.run(['g++','-std=c++17','-pedantic-errors','-I'+str(ROOT/'include'),'-I'+str(g),str(ROOT/'src/StateMachine.cpp'),str(g/(name+'.cpp')),str(main),'-o',str(exe)],check=True,capture_output=True)
                self.assertEqual(subprocess.run([str(exe)],timeout=10).returncode,0,f)
if __name__=='__main__': unittest.main()
