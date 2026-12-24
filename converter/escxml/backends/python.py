"""Stage 1 Python source generator; consumes the same validated IR as C/C++."""
import json
import re
import shutil
from pathlib import Path
from .base import Backend

IDENT = re.compile(r'^[A-Za-z_][A-Za-z_0-9]*$')

class PythonBackend(Backend):
    name = 'python'

    def emit(self, machine, output, options):
        states = []
        def walk(nodes):
            for s in nodes:
                if s.kind not in ('state', 'final', 'parallel') or s.invokes or s.history_type or s.initial_transition:
                    raise NotImplementedError('python stage 2: state/final/parallel only; history and invoke are pending')
                if len(s.initial)>1: raise NotImplementedError('python stage 1: multiple initial targets')
                def actions(items):
                    result=[]
                    for a in items:
                        if a.kind in ('__scxml_block', '__script_group'):
                            result.extend(actions(a.children))
                            continue
                        if a.kind=='if':
                            condition=a.attributes.get('cond')
                            if not condition: raise NotImplementedError('python if requires cond')
                            branches=[]
                            body=[]
                            for child in a.children:
                                if child.kind in ('elseif','else'):
                                    branches.append({'cond':condition,'actions':actions(body)})
                                    condition=child.attributes.get('cond') if child.kind=='elseif' else None
                                    if child.kind=='elseif' and not condition:
                                        raise NotImplementedError('python elseif requires cond')
                                    body=list(child.children)
                                else:
                                    body.append(child)
                            branches.append({'cond':condition,'actions':actions(body)})
                            if any(branch['cond'] is None for branch in branches[:-1]):
                                raise NotImplementedError('python else must be last')
                            result.append({'kind':'if','branches':branches})
                            continue
                        if a.kind not in ('assign','raise','send') or a.children:
                            raise NotImplementedError('python stage 1 action: '+a.kind)
                        if a.kind=='assign' and (not IDENT.fullmatch(a.attributes.get('location','')) or not a.attributes.get('expr')):
                            raise NotImplementedError('python stage 1 assignment')
                        if a.kind=='send':
                            attrs=a.attributes
                            if not attrs.get('event') or not attrs.get('target','').startswith('#_scxml_') or any(attrs.get(k) for k in ('eventexpr','targetexpr','delay','delayexpr','typeexpr','namelist')):
                                raise NotImplementedError('python stage 4: only immediate literal SCXML session send')
                        result.append({'kind':a.kind,'attrs':a.attributes})
                    return result
                transitions=[]
                for t in s.transitions:
                    if len(t.targets)>1 or t.transition_type not in ('external','internal'):
                        raise NotImplementedError('python stage 1 transition targets/type')
                    transitions.append({'events':t.events,'condition':t.condition,'targets':t.targets,'type':t.transition_type,'actions':actions(t.executable)})
                states.append({'id':s.id,'kind':s.kind,'parent':s.parent,'initial':s.initial,'onentry':actions(s.onentry),'onexit':actions(s.onexit),'transitions':transitions,'done_data':s.done_data_expression})
                walk(s.states)
        walk(machine.states)
        for d in machine.data:
            if d.owner_state or not IDENT.fullmatch(d.id): raise NotImplementedError('python stage 1 datamodel declaration')
        dest=Path(output)/(options.name or Path(machine.source).stem)
        dest.mkdir(parents=True,exist_ok=True)
        spec={'name':machine.name or dest.name,'initial':machine.initial,'states':states,'data':[{'id':d.id,'expr':d.expression} for d in machine.data]}
        (dest/'machine.json').write_text(json.dumps(spec,indent=2)+'\n',encoding='utf-8')
        shutil.copyfile(Path(__file__).resolve().parents[3]/'runtime/python/state_machine.py',dest/'state_machine.py')
        (dest/'machine.py').write_text('''"""Generated ESCXML machine factory. Safe to load alongside other machines."""
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

def create_machine():
    runtime_path = HERE / 'state_machine.py'
    # A private module per generated machine avoids sys.modules collisions.
    module_spec = importlib.util.spec_from_file_location(
        '_escxml_runtime_' + str(abs(hash(str(HERE)))), runtime_path)
    runtime = importlib.util.module_from_spec(module_spec)
    module_spec.loader.exec_module(runtime)
    data = json.loads((HERE / 'machine.json').read_text(encoding='utf-8'))
    return runtime.StateMachine(data)
''',encoding='utf-8')
        expected=options.explicit_final
        (dest/'main.py').write_text('''#!/usr/bin/env python3
from pathlib import Path
import importlib.util

HERE = Path(__file__).resolve().parent
module_spec = importlib.util.spec_from_file_location('escxml_generated_machine', HERE / 'machine.py')
module = importlib.util.module_from_spec(module_spec)
module_spec.loader.exec_module(module)

def main():
    machine = module.create_machine()
    machine.run()
    return 0 if machine.final_state == EXPECTED else 1

if __name__ == '__main__':
    raise SystemExit(main())
'''.replace('EXPECTED',repr(expected) if expected else "'fail'"),encoding='utf-8')
