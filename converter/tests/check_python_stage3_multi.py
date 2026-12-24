"""Regression: two generated ESCXML machines in one Python process."""
from pathlib import Path
import importlib.util
import sys

root=Path(__file__).resolve().parents[2]

def load(name):
    path=root/'generated'/name/'machine.py'
    spec=importlib.util.spec_from_file_location('escxml_'+name,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.create_machine()

a=load('py_stage1')
b=load('py_stage2')
assert a is not b and a.values is not b.values and a.queue is not b.queue
assert a.run()=='pass'
assert b.run()=='pass'
a.values['independent']=42
assert 'independent' not in b.values
print('two independent machines: PASS')
