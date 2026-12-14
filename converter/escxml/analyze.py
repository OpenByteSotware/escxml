from .diagnostics import Diagnostic, DiagnosticError
from .model import AnalyzedMachine, AnalyzedState, AnalyzedTransition, StorageRequirements

def _walk(states):
    for state in states:
        yield state
        yield from _walk(state.states)

def _ancestors(index, parents):
    result=[]
    while index is not None:
        result.append(index); index=parents[index]
    return result

def _is_descendant(state, ancestor, parents):
    while state is not None:
        if state == ancestor: return True
        state=parents[state]
    return False

def _lcca(source, targets, parents):
    if not targets: return None
    # W3C computeTransitionDomain uses the least common *proper* compound
    # ancestor for external transitions. Starting at the source parent makes
    # external source-to-descendant and self transitions exit/re-enter source.
    source_parent=parents[source]
    chains=[_ancestors(t, parents) for t in targets]
    candidate=source_parent
    while candidate is not None:
        if candidate not in targets and all(candidate in chain for chain in chains): return candidate
        candidate=parents[candidate]
    return None

def _descendants(root, parents):
    return [i for i in range(len(parents)) if _is_descendant(i, root, parents)]

def _entry_path(target, domain, parents):
    path=[]; current=target
    while current is not None and current != domain:
        path.append(current); current=parents[current]
    return list(reversed(path))

def _initial_closure(state, flat, index_by_id, result, seen):
    if state in seen: return
    seen.add(state)
    node=flat[state]
    if node.kind == "parallel":
        for child in node.states:
            if child.kind == "history": continue
            index=index_by_id[child.id]
            if index not in seen: result.append(index)
            _initial_closure(index,flat,index_by_id,result,seen)
    elif node.kind == "state" and node.states:
        target_ids=node.initial if node.initial else [node.states[0].id]
        for target_id in target_ids:
            target=index_by_id[target_id]
            if target not in seen: result.append(target)
            _initial_closure(target,flat,index_by_id,result,seen)

def analyze(machine):
    flat=list(_walk(machine.states)); index_by_id={s.id:i for i,s in enumerate(flat)}
    parents=[index_by_id.get(s.parent) for s in flat]
    analyzed_states=[]
    for i,state in enumerate(flat):
        analyzed_states.append(AnalyzedState(i,state.id,state.kind,parents[i],state.depth,state.order,
            [index_by_id[c.id] for c in state.states],[index_by_id[x] for x in state.initial]))
    events=[]
    for state in flat:
        for transition in state.transitions:
            for event in transition.events:
                if event not in events: events.append(event)
    transitions=[]
    for source,state in enumerate(flat):
        if state.kind == "history": continue
        for transition in state.transitions:
            targets=[index_by_id[t] for t in transition.targets]
            effective=transition.transition_type; domain=None; exits=[]; entries=[]
            if targets:
                if effective == "internal" and (state.kind != "state" or not state.states or not all(t != source and _is_descendant(t,source,parents) for t in targets)):
                    effective="external"
                domain=source if effective == "internal" else _lcca(source,targets,parents)
                # None represents the implicit SCXML document root. Its descendants
                # are every explicit state in the generated machine.
                domain_desc=set(i for i in _descendants(domain,parents) if i != domain) if domain is not None else set(range(len(flat)))
                exits=sorted(domain_desc,key=lambda i:(-flat[i].depth,-flat[i].order))
                seen=set()
                for target in targets:
                    for entered in _entry_path(target,domain,parents):
                        if entered not in seen: entries.append(entered);seen.add(entered)
                for target in targets:
                    if flat[target].kind != "history":
                        _initial_closure(target,flat,index_by_id,entries,set())
                entries.sort(key=lambda i:(flat[i].depth,flat[i].order))
            transitions.append(AnalyzedTransition(len(transitions),source,targets,list(transition.events),transition.condition,
                transition.transition_type,effective,domain,exits,entries,transition.order))
    conflicts=[]; preemptions=[]
    for left in transitions:
        crow=[]; prow=[]; left_exit=set(left.exit_indices)
        for right in transitions:
            conflict=left.index != right.index and bool(left_exit.intersection(right.exit_indices))
            if conflict: crow.append(right.index)
            if conflict and left.document_order < right.document_order: prow.append(right.index)
        conflicts.append(crow); preemptions.append(prow)
    history=[s for s in flat if s.kind == "history"]
    max_history=0
    for h in history:
        owner=index_by_id.get(h.parent); max_history=max(max_history,len(_descendants(owner,parents)) if owner is not None else 0)
    atomic=sum(1 for s in flat if s.kind in ("final",) or (s.kind=="state" and not s.states))
    storage=StorageRequirements(len(flat),len(events),len(transitions),(len(flat)+7)//8,(len(flat)+7)//8,
        atomic,max((len(t.exit_indices) for t in transitions),default=1),max((len(t.entry_indices) for t in transitions),default=1),
        len(history),(max_history+7)//8 if history else 0)
    return AnalyzedMachine(machine,analyzed_states,transitions,events,conflicts,preemptions,storage)
