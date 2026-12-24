"""ESCXML Python Stage 1 runtime: deterministic single-region event loop."""
import ast
import collections
import re

UNDEFINED = object()

class ExpressionError(ValueError):
    pass

def expression(text, values, in_state=None):
    if text is None: return None
    s=text.strip()
    s=re.sub(r'\btrue\b','True',s)
    s=re.sub(r'\bfalse\b','False',s)
    s=re.sub(r'\bnull\b','None',s)
    s=re.sub(r'\bundefined\b','__undefined__',s)
    s=s.replace('===','==').replace('!==','!=').replace('&&',' and ').replace('||',' or ')
    s=re.sub(r'(?<![=!<>])!(?!=)',' not ',s).strip()
    try: node=ast.parse(s,mode='eval').body
    except SyntaxError as e: raise ExpressionError(str(e)) from e
    def ev(n):
        if isinstance(n,ast.Constant) and type(n.value) in (str,int,float,bool,type(None)): return n.value
        if isinstance(n,ast.Name) and n.id == '__undefined__': return UNDEFINED
        if isinstance(n,ast.Name) and n.id in values: return values[n.id]
        if isinstance(n,ast.Attribute) and isinstance(n.value,ast.Name) and n.value.id == '_event' and n.attr in ('name','data','type','origin','origintype','sendid','invokeid'):
            return values.get('_event', {}).get(n.attr, UNDEFINED)
        if (isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and
                n.func.id=='In' and len(n.args)==1 and not n.keywords and
                isinstance(n.args[0],ast.Constant) and isinstance(n.args[0].value,str)):
            if in_state is None: raise ExpressionError('In() requires active-state context')
            return in_state(n.args[0].value)
        if isinstance(n,ast.BinOp) and isinstance(n.op,(ast.Add,ast.Sub,ast.Mult,ast.Div,ast.Mod)):
            a,b=ev(n.left),ev(n.right)
            return {ast.Add:lambda:a+b,ast.Sub:lambda:a-b,ast.Mult:lambda:a*b,ast.Div:lambda:a/b,ast.Mod:lambda:a%b}[type(n.op)]()
        if isinstance(n,ast.UnaryOp) and isinstance(n.op,(ast.Not,ast.USub,ast.UAdd)):
            a=ev(n.operand)
            return not a if isinstance(n.op,ast.Not) else (-a if isinstance(n.op,ast.USub) else +a)
        if isinstance(n,ast.BoolOp) and isinstance(n.op,(ast.And,ast.Or)):
            if isinstance(n.op,ast.And):
                for v in n.values:
                    if not ev(v): return False
                return True
            for v in n.values:
                if ev(v): return True
            return False
        if isinstance(n,ast.Compare) and len(n.ops)==1:
            a,b=ev(n.left),ev(n.comparators[0]); op=n.ops[0]
            if isinstance(op,ast.Eq): return type(a)==type(b) and a==b
            if isinstance(op,ast.NotEq): return type(a)!=type(b) or a!=b
            if isinstance(op,ast.Lt): return a<b
            if isinstance(op,ast.LtE): return a<=b
            if isinstance(op,ast.Gt): return a>b
            if isinstance(op,ast.GtE): return a>=b
        raise ExpressionError('unsupported expression: '+text)
    return ev(node)

class StateMachine:
    def __init__(self,spec):
        self.spec=spec
        self.states={s['id']:s for s in spec['states']}
        self.values={}
        self.queue=collections.deque()
        self.active=[]
        self.final_state=None
        self.steps=0
        self.completed=set()
        self.initialized=False
        self.send_callback=None
        self.current_event={}

    def in_state(self, state_id):
        if state_id not in self.states:
            return False
        return state_id in self.active

    def evaluate(self,text):
        return expression(text,{**self.values,'_event':self.current_event},self.in_state)

    def actions(self,items):
        for a in items:
            attr=a.get('attrs',{})
            if a['kind']=='assign': self.values[attr['location']]=self.evaluate(attr['expr'])
            elif a['kind']=='raise': self.queue.append(attr['event'])
            elif a['kind']=='if':
                for branch in a['branches']:
                    if branch['cond'] is None or self.evaluate(branch['cond']):
                        self.actions(branch['actions'])
                        break
            elif a['kind']=='send':
                if self.send_callback is None:
                    raise RuntimeError('SCXML send requires a registered session router')
                self.send_callback(attr['target'],attr['event'])

    def children(self, sid):
        return [s['id'] for s in self.spec['states'] if s['parent']==sid]

    def is_descendant(self, child, parent):
        while child is not None:
            if child==parent: return True
            child=self.states[child]['parent']
        return False

    def enter(self,id,descend=True):
        s=self.states[id]
        self.active.append(id)
        self.actions(s['onentry'])
        if s['kind']=='final':
            if s['parent'] is None:
                self.final_state=id
            else:
                self.check_completion(s['parent'])
        elif not descend:
            return
        elif s['kind']=='parallel':
            for c in self.children(id): self.enter(c)
            self.check_completion(id)
        else:
            child=s['initial'] or self.children(id)[:1]
            for c in child: self.enter(c)

    def check_completion(self,id):
        if id is None or id not in self.active or id in self.completed: return
        s=self.states[id]
        children=self.children(id)
        if s['kind']=='parallel':
            done=bool(children) and all(c in self.completed for c in children)
        else:
            done=any(self.states[c]['kind']=='final' and c in self.active for c in children)
        if done:
            self.completed.add(id)
            final_child=next((c for c in children if self.states[c]['kind']=='final' and c in self.active),None)
            payload=self.evaluate(self.states[final_child]['done_data']) if final_child and self.states[final_child].get('done_data') is not None else UNDEFINED
            self.queue.append(('done.state.'+id,payload))
            self.check_completion(s['parent'])

    def ancestors(self, sid):
        result=[]
        while sid is not None:
            result.append(sid)
            sid=self.states[sid]['parent']
        return result

    def enabled(self, event):
        # Atomic leaves first, ancestors after their descendants. Document order
        # breaks ties, while a descendant transition preempts its ancestor.
        leaves=[sid for sid in self.active if not any(
            other != sid and self.is_descendant(other,sid) for other in self.active)]
        selected=[]
        claimed=set()
        for leaf in leaves:
            for sid in self.ancestors(leaf):
                if sid in claimed: break
                found=None
                for t in self.states[sid]['transitions']:
                    if event is None and t['events']: continue
                    if event is not None and (not t['events'] or not any(
                        event==e or event.startswith(e+'.') or e=='*' for e in t['events'])): continue
                    if t['condition'] and not self.evaluate(t['condition']): continue
                    found=t
                    break
                if found is not None:
                    selected.append((sid,found))
                    claimed.update(self.ancestors(sid))
                    break
        # Select nonconflicting transitions, respecting region separation.
        accepted=[]
        exited=set()
        for sid,t in selected:
            domain=self.domain(sid,t)
            exits=self.exit_set(domain,sid,t)
            if exits & exited: continue
            accepted.append((sid,t,domain,exits))
            exited.update(exits)
        return accepted

    def domain(self, source, t):
        targets=t['targets']
        if not targets: return None
        # Legal internal transitions from a compound source to proper descendants
        # preserve the source state. Invalid internal transitions are external.
        if (t.get('type') == 'internal' and self.states[source]['kind'] == 'state'
                and self.children(source) and all(target != source and
                self.is_descendant(target, source) for target in targets)):
            return source
        # External transitions exit their source, including self-transitions.
        for ancestor in self.ancestors(source):
            if ancestor in self.states and self.states[ancestor]['kind']=='state' and all(
                self.is_descendant(target,ancestor) and target != ancestor for target in targets):
                return ancestor
        for ancestor in self.ancestors(source)[1:]:
            if all(self.is_descendant(target,ancestor) for target in targets): return ancestor
        return None

    def exit_set(self,domain,source,t):
        if not t['targets']: return set()
        if domain is None: return set(self.active)
        # Exit descendants of domain; when domain is the source, exit it too
        # for external transitions to descendants.
        internal = (t.get('type') == 'internal' and domain == source
                    and self.states[source]['kind'] == 'state'
                    and self.children(source) and all(target != source and
                    self.is_descendant(target, source) for target in t['targets']))
        return {sid for sid in self.active if self.is_descendant(sid,domain)
                and (sid != domain or (domain == source and not internal))}

    def take(self, transitions):
        exits=set().union(*(entry[3] for entry in transitions))
        for sid in reversed(self.active[:]):
            if sid in exits:
                self.actions(self.states[sid]['onexit'])
                self.active.remove(sid)
                self.completed.discard(sid)
        for source,t,domain,_ in transitions:
            self.actions(t['actions'])
        for source,t,domain,_ in transitions:
            for target in t['targets']:
                chain=[]
                cur=target
                while cur is not None and cur != domain and cur not in self.active:
                    chain.append(cur)
                    cur=self.states[cur]['parent']
                for sid in reversed(chain):
                    self.enter(sid, descend=(sid==target))

    def select(self,event):
        return self.enabled(event)

    def transition(self,t):
        # Compatibility for callers using a transition dictionary.
        source=next(sid for sid in self.active if t in self.states[sid]['transitions'])
        self.take([(source,t,self.domain(source,t),self.exit_set(self.domain(source,t),source,t))])

    def post(self,event):
        self.queue.append(event)

    def run(self,max_steps=10000):
        if not self.initialized:
            self.initialized=True
            for d in self.spec['data']: self.values[d['id']]=expression(d['expr'],self.values)
            roots=self.spec['initial'] or [s['id'] for s in self.spec['states'] if s['parent'] is None][:1]
            for r in roots: self.enter(r)
        while self.final_state is None:
            self.steps+=1
            if self.steps>max_steps: raise RuntimeError('SCXML stabilization step limit')
            t=self.select(None)
            if t: self.take(t); continue
            if not self.queue: break
            queued=self.queue.popleft()
            event,payload=queued if isinstance(queued,tuple) else (queued,UNDEFINED)
            self.current_event={'name':event,'data':payload,'type':'internal'}
            t=self.select(event)
            if t: self.take(t)
        return self.final_state
