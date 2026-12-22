import pathlib
import subprocess
import sys
import tempfile
import unittest
ROOT = pathlib.Path(__file__).resolve().parents[2]
class CppBindingRegression(unittest.TestCase):
    def test_early_and_late(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            output = pathlib.Path(tmp) / 'generated'
            for number, label in [(279, 'early'), (280, 'late')]:
                with self.subTest(binding=label):
                    name = 'w3c_test' + str(number)
                    subprocess.run([sys.executable, str(ROOT/'converter/escxmlc.py'),
                        str(ROOT/'conformance/w3c/official/ecmascript'/('check%d_%s.scxml' % (number,label))),
                        '--backend','cpp','--output',str(output),'--name',name,'--explicit-final','pass'],check=True)
                    folder = output/name
                    source = (folder/(name+'.cpp')).read_text()
                    if number == 279:
                        self.assertIn('m.initializeData("futureValue", escxml::Value::numberValue(279));',source)
                    exe = pathlib.Path(tmp)/name
                    subprocess.run(['g++','-std=c++17','-I'+str(ROOT/'include'),'-I'+str(folder),
                        str(folder/'main.cpp'),str(folder/(name+'.cpp')),str(ROOT/'src/StateMachine.cpp'),'-o',str(exe)],check=True)
                    self.assertEqual(subprocess.run([str(exe)]).returncode,0)
if __name__ == '__main__': unittest.main()
