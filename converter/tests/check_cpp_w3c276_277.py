#!/usr/bin/env python3
"""Focused C++17 official W3C 276/277 regression runner."""
import pathlib, subprocess, sys, re
root=pathlib.Path(__file__).resolve().parents[2]
for n in (276,277,280,294,323,338,347,354,404,423):
    name=f'w3c_test{n}_pass'
    src=root/'conformance/w3c/mandatory/Auto'/f'test{n}.scxml'
    out=root/'generated'
    subprocess.run([sys.executable,str(root/'converter/escxmlc.py'),str(src),'--backend','cpp','--output',str(out),'--name',name,'--explicit-final','pass'],check=True,cwd=root)
    folder=out/name
    sources=[str(p) for p in folder.glob('*.cpp')]+[str(root/'src/StateMachine.cpp')]
    text=(folder/(name+'.cpp')).read_text()
    for child in re.findall(r'#include "\.\./([^/]+)/[^/]+\.hpp"',text):
        sources.extend(str(p) for p in (out/child).glob('*.cpp') if p.name!='main.cpp')
    exe=folder/(name+'_test')
    subprocess.run(['g++','-std=c++17','-I'+str(root/'include'),'-I'+str(folder),*sources,'-o',str(exe)],check=True,cwd=root)
    subprocess.run([str(exe)],check=True,timeout=10,cwd=root)
    print(f'{n}: PASS exit 0')
