"""Stage 6 regression using existing SCXML fixtures."""
import subprocess
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
CASES=(310,411,409,505,506,533,504,403,404,405,406,503,396,399)
def main():
    output=ROOT/'converter'/'tests'/'.generated_python_stage6'
    for n in CASES:
        src=ROOT/'conformance'/'w3c'/'adapted'/'ecmascript'/('test%d.scxml'%n)
        if not src.is_file(): raise FileNotFoundError(src)
        name='stage6_%d'%n
        subprocess.run([sys.executable,str(ROOT/'converter'/'escxmlc.py'),str(src),'--backend','python','--output',str(output),'--name',name,'--explicit-final','pass'],check=True)
        subprocess.run([sys.executable,str(output/name/'main.py')],check=True)
        print('Adapted W3C %d: PASS'%n)
    subprocess.run([sys.executable,str(ROOT/'converter'/'tests'/'check_python_multimachine.py')],check=True)
    print('Stage 6: %d adapted fixtures + multi-machine PASS'%len(CASES))
if __name__=='__main__':
    try: main()
    except (FileNotFoundError,subprocess.CalledProcessError) as e:
        print('Stage 6 FAIL:',e,file=sys.stderr)
        raise SystemExit(1)
