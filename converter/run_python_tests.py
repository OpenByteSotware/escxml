#!/usr/bin/env python3
"""Run generated ESCXML bytecode with the interpreter that compiled it."""
import argparse
import importlib.util
import py_compile
import subprocess
import sys
from pathlib import Path


def run_suite(root, executable=None):
    root=Path(root).resolve()
    if not root.is_dir():
        print('Missing generated folder:',root,file=sys.stderr)
        return 2
    # Enumerate actual files, not cmd.exe FOR /R filename candidates.
    folders=sorted({p.parent for p in root.rglob('main.pyc') if p.is_file()} |
                   {p.parent for p in root.rglob('main.py') if p.is_file()})
    total=failed=0
    python=executable or sys.executable
    for folder in folders:
        main=folder/'main.pyc'
        runtime=folder/'state_machine.pyc'
        spec=folder/'machine.json'
        sources=(folder/'state_machine.py',folder/'main.py')
        total+=1
        try:
            if not spec.is_file():
                raise RuntimeError('machine.json is missing')
            for source, bytecode in zip(sources,(runtime,main)):
                if source.is_file():
                    # Always rebuild from source with THIS interpreter, including stale bytecode.
                    py_compile.compile(str(source),cfile=str(bytecode),doraise=True)
                elif not bytecode.is_file():
                    raise RuntimeError('missing source and bytecode: '+str(source))
                elif bytecode.read_bytes()[:4]!=importlib.util.MAGIC_NUMBER:
                    raise RuntimeError('incompatible Python bytecode; regenerate with this Python version: '+str(bytecode))
            print('Running:',str(main),flush=True)
            result=subprocess.run([python,str(main)],check=False)
            if result.returncode:
                failed+=1
                print('FAILURE:',str(main),'returned exit code',result.returncode,flush=True)
        except (OSError,RuntimeError,py_compile.PyCompileError) as exc:
            failed+=1
            print('FAILURE:',str(main),exc,flush=True)
    print('Total Python files executed:',total)
    print('Total failures:',failed)
    return 2 if total==0 else (1 if failed else 0)


def main(argv=None):
    parser=argparse.ArgumentParser(description='Run compiled ESCXML Python machines')
    parser.add_argument('generated',nargs='?',default='generated',type=Path)
    args=parser.parse_args(argv)
    return run_suite(args.generated)

if __name__=='__main__':
    raise SystemExit(main())
