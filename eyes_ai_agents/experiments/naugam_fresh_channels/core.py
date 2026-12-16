import hashlib
import itertools as it
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

class Circuit:
    def __init__(self):self.n=0; self.clauses=[]; self.ops=[]
    def var(self):self.n+=1; return self.n
    def clause(self,*lits):self.clauses.append(tuple(lits))
    def xor(self,a,b):
        y=self.var(); self.ops.append(['xor',y,a,b])
        for clause in [(a,b,-y),(-a,-b,-y),(a,-b,y),(-a,b,y)]:self.clause(*clause)
        return y
    def mux(self,s,t,f):
        y=self.var(); self.ops.append(['mux',y,s,t,f])
        for clause in [(-s,-t,y),(-s,t,-y),(s,-f,y),(s,f,-y)]:self.clause(*clause)
        return y
    def direct_swap(self,hq,hp,partner,original,constant):
        # Requires hq/hp mutually exclusive, entailed by global exactly-one.
        y=self.var(); self.ops.append(['direct_swap',y,hq,hp,partner,original,constant])
        self.clause(-hq,-partner,y); self.clause(-hq,partner,-y)
        self.clause(-hp,y if constant else -y)
        self.clause(hq,hp,-original,y); self.clause(hq,hp,original,-y)
        return y
    def exactly_one(self,x):
        self.clause(*x)
        if len(x)<=1:return
        previous=None
        for i in range(len(x)-1):
            q=self.var()
            if previous is None:self.ops.append(['copy',q,x[i]])
            else:self.ops.append(['or',q,previous,x[i]])
            self.clause(-x[i],q)
            if previous is not None:self.clause(-previous,q); self.clause(-x[i],-previous)
            previous=q
        self.clause(-x[-1],-previous)

def graph(rows):
    children=[{}]; edges=[]; paths=[]
    for row in rows:
        node=0; path=[]
        for c in row:
            if c not in children[node]:
                child=len(children); children[node][c]=child; children.append({}); edges.append((node,c,child))
            node=children[node][c]; path.append(node-1)
        paths.append(path)
    assert all(child==e+1 for e,(_,_,child) in enumerate(edges))
    return children,edges,paths

def build(rows,param):
    p,d,s,k=param; w=(p-1).bit_length(); circuit=Circuit(); root=[tuple(circuit.var() for _ in range(w)) for _ in range(p)]; extra=[]
    def add_channel(state,selectors,code,shift,forward):
        by_slot={(h+shift)%p:h for h in range(k)}
        for slot,bits in enumerate(state):
            mismatch=[-v if code>>bit&1 else v for bit,v in enumerate(bits)]
            if slot in by_slot:
                selector=selectors[by_slot[slot]]
                extra.append(len(circuit.clauses)); circuit.clause(selector,*mismatch)
                if forward:
                    for bit,v in enumerate(bits):
                        extra.append(len(circuit.clauses)); circuit.clause(-selector,v if code>>bit&1 else -v)
            else:
                extra.append(len(circuit.clauses)); circuit.clause(*mismatch)
    for bits in root:
        for value in range(p,1<<w):circuit.clause(*[-v if value>>j&1 else v for j,v in enumerate(bits)])
    for a,b in it.combinations(range(p),2):circuit.clause(*[circuit.xor(x,y) for x,y in zip(root[a],root[b])])
    children,edges,paths=graph(rows); states=[None]*len(children); states[0]=root; heads=[]
    for e,(parent,c,child) in enumerate(edges):
        source=states[parent]; selectors=[circuit.var() for _ in range(k)]; heads.append(selectors); circuit.exactly_one(selectors)
        for h,selector in enumerate(selectors):
            for bit,v in enumerate(source[h]):circuit.clause(-selector,v if c>>bit&1 else -v)
        add_channel(source,selectors,c,0,False)
        # One simultaneous output per destination. The partner receives c,
        # known from the parent readout; all other cards inherit their slot.
        assert k==p,'This representation currently gives all p input heads'
        state=list(source)
        if d%p:
            state=[tuple(circuit.direct_swap(selectors[q],selectors[(q-d)%p],
                source[(q+d)%p][bit],v,c>>bit&1)for bit,v in enumerate(bits))
                for q,bits in enumerate(source)]
        states[child]=state[-s:]+state[:-s] if s else state
        add_channel(states[child],selectors,c,(d+s)%p,True)
    schema=dict(parameter=list(param),rows=rows,width=w,root=root,heads=heads,edges=edges,paths=paths,states=states,
                operations=circuit.ops,variables=circuit.n,clauses=len(circuit.clauses),channel_clause_indices=extra,
                channel_mode='complete_parent_and_child_emitted_card',swap_encoding='direct_guarded_destination')
    return circuit,schema

def values(schema,key,inputs):
    p,d,s,k=schema['parameter']; out=bytearray(schema['variables']+1)
    for slot,bits in enumerate(schema['root']):
        for bit,v in enumerate(bits):out[v]=key[slot]>>bit&1
    chosen={}
    for path,word in zip(schema['paths'],inputs):
        assert len(path)==len(word)
        for e,h in zip(path,word):
            if e in chosen:assert chosen[e]==h
            chosen[e]=h
    assert len(chosen)==len(schema['edges'])
    for e,h in chosen.items():out[schema['heads'][e][h]]=1
    for kind,y,*args in schema['operations']:
        if kind=='xor':out[y]=out[args[0]]^out[args[1]]
        elif kind=='mux':out[y]=out[args[1]] if out[args[0]] else out[args[2]]
        elif kind=='copy':out[y]=out[args[0]]
        elif kind=='or':out[y]=out[args[0]]|out[args[1]]
        elif kind=='direct_swap':
            hq,hp,partner,original,constant=args
            out[y]=out[partner] if out[hq] else constant if out[hp] else out[original]
        else:raise ValueError(kind)
    return out

def verify_clauses(clauses,assignment):
    for i,clause in enumerate(clauses):
        assert any(bool(assignment[abs(v)])==(v>0) for v in clause),(i,clause)
    return len(clauses)

def write(tag,circuit,schema):
    cnf=HERE/(tag+'.cnf')
    with cnf.open('w',encoding='ascii',newline='\n') as f:
        f.write(f'p cnf {circuit.n} {len(circuit.clauses)}\n')
        for clause in circuit.clauses:f.write(' '.join(map(str,clause))+' 0\n')
    schema['cnf_sha256']=sha(cnf); (HERE/(tag+'_schema.json')).write_text(json.dumps(schema,separators=(',',':'))+'\n')
    return cnf

def decode_model(schema,assignment):
    key=[sum(int(bool(assignment[v]))<<bit for bit,v in enumerate(bits)) for bits in schema['root']]
    assert sorted(key)==list(range(schema['parameter'][0]))
    selected=[]
    for selectors in schema['heads']:
        which=[i for i,v in enumerate(selectors) if assignment[v]]; assert len(which)==1; selected.append(which[0])
    return key,[[selected[e] for e in path] for path in schema['paths']]
