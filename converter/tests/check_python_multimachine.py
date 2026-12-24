"""Compile two SCXML fixtures and execute an actual send/response/ack exchange."""
import importlib.util
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'converter' / 'tests' / '.generated_multimachine'
NAMES = ('machine_a', 'machine_b')

def load(name):
    path = OUT / name / 'machine.py'
    spec = importlib.util.spec_from_file_location('escxml_factory_' + name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.create_machine()

def main():
    for name in NAMES:
        source = ROOT / 'converter' / 'tests' / 'fixtures' / ('python_multimachine_' + name[-1] + '_pass_fail.scxml')
        subprocess.run([sys.executable, str(ROOT / 'converter' / 'escxmlc.py'), str(source), '--backend', 'python', '--output', str(OUT), '--name', name, '--explicit-final', 'pass'], check=True)
    machines = {name: load(name) for name in NAMES}
    trace = []
    def router(source):
        def send(target, event):
            prefix = '#_scxml_'
            if not target.startswith(prefix) or target[len(prefix):] not in machines:
                raise RuntimeError('Unknown SCXML session: ' + target)
            dest = target[len(prefix):]
            if machines[dest].final_state is not None:
                raise RuntimeError('Event delivered to terminated session: ' + dest)
            trace.append((source, dest, event))
            machines[dest].post(event)
        return send
    for name, machine in machines.items():
        machine.send_callback = router(name)
    for _ in range(16):
        for machine in machines.values():
            if machine.final_state is None:
                machine.run()
        if all(machine.final_state is not None for machine in machines.values()):
            break
        if not any(machine.queue for machine in machines.values()):
            raise AssertionError('Both machines stalled before final pass')
    expected = [('machine_a','machine_b','request'), ('machine_b','machine_a','response'), ('machine_a','machine_b','acknowledge')]
    assert trace == expected, (trace, expected)
    assert all(m.final_state == 'pass' for m in machines.values()), {n:m.final_state for n,m in machines.items()}
    assert machines['machine_a'] is not machines['machine_b']
    assert machines['machine_a'].queue is not machines['machine_b'].queue
    print('Multi-machine SCXML send exchange: PASS')
    print('Events:', trace)
    print('Machine A: pass; Machine B: pass')
    return 0

if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except Exception as exc:
        print('Multi-machine SCXML send exchange: FAIL:', exc, file=sys.stderr)
        raise SystemExit(1)
