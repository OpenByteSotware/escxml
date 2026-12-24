"""ESCXML Python Stage 1 runtime: deterministic single-region event loop."""
import ast
import collections
import re

class ExpressionError(ValueError):
    pass

def expression(text, values):
    if text is None: return None
    s=text.strip()
    s=re.sub(r'\btrue\b','True',s)
    s=re.sub(r'\bfalse\b','False',s)
    s=re.sub(r'\bnull\b','None',s)
    s=s.replace('===','==').replace('!==','!=').replace('&&',' and ').replace('||',' or ')
    s=re.sub(r'(?<![=!<>])!(?!=)',' not ',s).strip()
    try: node=ast.parse(s,mode='eval').body
    except SyntaxError as e: raise ExpressionError(str(e)) from e
    def ev(n):
        if isinstance(n,ast.Constant) and type(n.value) in (str,int,float,bool,type(None)): return n.value
        if isinstance(n,ast.Name) and n.id in values: return values[n.id]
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

    def actions(self,items):
        for a in items:
            attr=a['attrs']
            if a['kind']=='assign': self.values[attr['location']]=expression(attr['expr'],self.values)
            elif a['kind']=='raise': self.queue.append(attr['event'])

    def enter(self,id):
        s=self.states[id]
        self.active.append(id)
        self.actions(s['onentry'])
        if s['kind']=='final':
            if s['parent'] is None: self.final_state=id
            else: raise NotImplementedError('stage 1 compound completion events')
        else:
            child=s['initial'] or [x['id'] for x in self.spec['states'] if x['parent']==id][:1]
            for c in child: self.enter(c)

    def transition(self,t):
        target=t['targets'][0] if t['targets'] else None
        if target is not None:
            # Stage 1 handles root-level transitions and nested entry paths.
            while self.active:
                sid=self.active.pop()
                self.actions(self.states[sid]['onexit'])
            self.actions(t['actions'])
            path=[]; sid=target
            while sid is not None:
                path.append(sid); sid=self.states[sid]['parent']
            for p in reversed(path[:-1]):
                self.active.append(p)
                self.actions(self.states[p]['onentry'])
            self.enter(target)
        else: self.actions(t['actions'])

    def select(self,event):
        for sid in reversed(self.active):
            for t in self.states[sid]['transitions']:
                if event is None and t['events']: continue
                if event is not None and (not t['events'] or not any(event==e or event.startswith(e+'.') or e=='*' for e in t['events'])): continue
                if t['condition'] and not expression(t['condition'],self.values): continue
                return t
        return None

    def run(self,max_steps=10000):
        for d in self.spec['data']: self.values[d['id']]=expression(d['expr'],self.values)
        roots=self.spec['initial'] or [s['id'] for s in self.spec['states'] if s['parent'] is None][:1]
        for r in roots: self.enter(r)
        while self.final_state is None:
            self.steps+=1
            if self.steps>max_steps: raise RuntimeError('SCXML stabilization step limit')
            t=self.select(None)
            if t is not None: self.transition(t); continue
            if not self.queue: break
            event=self.queue.popleft()
            t=self.select(event)
            if t is not None: self.transition(t)
        return self.final_state
