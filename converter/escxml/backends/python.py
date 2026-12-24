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
                        if a.kind not in ('assign','raise') or a.children:
                            raise NotImplementedError('python stage 1 action: '+a.kind)
                        if a.kind=='assign' and (not IDENT.fullmatch(a.attributes.get('location','')) or not a.attributes.get('expr')):
                            raise NotImplementedError('python stage 1 assignment')
                        result.append({'kind':a.kind,'attrs':a.attributes})
                    return result
                transitions=[]
                for t in s.transitions:
                    if len(t.targets)>1 or t.transition_type!='external':
                        raise NotImplementedError('python stage 1 transition targets/type')
                    transitions.append({'events':t.events,'condition':t.condition,'targets':t.targets,'actions':actions(t.executable)})
                states.append({'id':s.id,'kind':s.kind,'parent':s.parent,'initial':s.initial,'onentry':actions(s.onentry),'onexit':actions(s.onexit),'transitions':transitions})
                walk(s.states)
        walk(machine.states)
        for d in machine.data:
            if d.owner_state or not IDENT.fullmatch(d.id): raise NotImplementedError('python stage 1 datamodel declaration')
        dest=Path(output)/(options.name or Path(machine.source).stem)
        dest.mkdir(parents=True,exist_ok=True)
        spec={'name':machine.name or dest.name,'initial':machine.initial,'states':states,'data':[{'id':d.id,'expr':d.expression} for d in machine.data]}
        (dest/'machine.json').write_text(json.dumps(spec,indent=2)+'\n',encoding='utf-8')
        shutil.copyfile(Path(__file__).resolve().parents[3]/'runtime/python/state_machine.py',dest/'state_machine.py')
        expected=options.explicit_final
        (dest/'main.py').write_text('''#!/usr/bin/env python3
import json
from pathlib import Path
from state_machine import StateMachine

def main():
    spec=json.loads((Path(__file__).resolve().parent/'machine.json').read_text(encoding='utf-8'))
    machine=StateMachine(spec)
    machine.run()
    return 0 if machine.final_state == %r else 1

if __name__ == '__main__':
    raise SystemExit(main())
''' % expected if expected else '''#!/usr/bin/env python3
import json
from pathlib import Path
from state_machine import StateMachine
spec=json.loads((Path(__file__).resolve().parent/'machine.json').read_text(encoding='utf-8'))
if __name__=='__main__':
    machine=StateMachine(spec)
    machine.run()
    raise SystemExit(1 if machine.final_state=='fail' else 0)
''',encoding='utf-8')
