"""Stage 5: existing adapted W3C SCXML fixtures, no new SCXML files."""
import subprocess
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
CASES=(505,506,533,504,403,404,405,406,503,396,399,375,376,377,378,407,570,417)

def main():
    out=ROOT/'converter'/'tests'/'.generated_python_stage5'
    for number in CASES:
        src=ROOT/'conformance'/'w3c'/'adapted'/'ecmascript'/('test%d.scxml'%number)
        if not src.is_file():
            raise RuntimeError('Missing existing conformance fixture: '+str(src))
        name='stage5_w3c_%d'%number
        subprocess.run([sys.executable,str(ROOT/'converter'/'escxmlc.py'),str(src),'--backend','python','--output',str(out),'--name',name,'--explicit-final','pass'],check=True)
        subprocess.run([sys.executable,str(out/name/'main.py')],check=True)
        print('W3C adapted %d: PASS (exit 0)'%number)
    subprocess.run([sys.executable,str(ROOT/'converter'/'tests'/'check_python_multimachine.py')],check=True)
    print('Stage 5: %d adapted fixtures + multi-machine PASS'%len(CASES))
    return 0

if __name__=='__main__':
    try: raise SystemExit(main())
    except (RuntimeError,subprocess.CalledProcessError) as exc:
        print('Stage 5 FAIL:',exc,file=sys.stderr)
        raise SystemExit(1)
