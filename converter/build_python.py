#!/usr/bin/env python3
"""Compile generated ESCXML Python machines to directly executable .pyc files."""
import argparse
import py_compile
from pathlib import Path


def compile_machine(folder):
    folder=Path(folder)
    main=folder/'main.py'
    runtime=folder/'state_machine.py'
    spec=folder/'machine.json'
    if not all(p.is_file() for p in (main,runtime,spec)):
        raise ValueError('not a generated ESCXML Python machine: '+str(folder))
    for source in (runtime,main):
        py_compile.compile(str(source),cfile=str(source.with_suffix('.pyc')),doraise=True)
    return folder/'main.pyc'


def main():
    parser=argparse.ArgumentParser(description='Compile ESCXML generated Python machines into discoverable .pyc files')
    parser.add_argument('--output',type=Path,default=Path('generated'))
    parser.add_argument('--name',help='compile one named machine; otherwise compile all')
    args=parser.parse_args()
    folders=[args.output/args.name] if args.name else sorted(p for p in args.output.iterdir() if p.is_dir() and (p/'main.py').exists())
    if not folders:
        parser.error('no generated Python machines found')
    for folder in folders:
        print('Compiled:',compile_machine(folder))
    return 0

if __name__=='__main__':
    raise SystemExit(main())
