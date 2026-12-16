import hashlib
import itertools
import json
from pathlib import Path
from circuit import Circuit

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def addmod(c,a,b,p):
    key=('variable',tuple(a),tuple(b),p)
    if key in c.mods:return c.mods[key]
    carry=-1;wide=[]
    for x,y in zip(a,b):
        pair=c.xor(x,y);wide.append(c.xor(pair,carry))
        carry=c.or_(c.and_(x,y),c.and_(pair,carry))
    wide.append(carry)
    wrap=c.ge(wide,p);sub=c.add(wide,(-p)%(1<<len(wide)))
    out=tuple(c.mux(wrap,x,y)for x,y in zip(sub[:-1],wide[:-1]))
    c.mods[key]=out;return out

def graph(rows):
    children=[{}];edges=[];paths=[]
    for row in rows:
        node=0;path=[]
        for card in row:
            if card not in children[node]:
                child=len(children);children[node][card]=child;children.append({});edges.append((node,card,child))
            node=children[node][card];path.append(node-1)
        paths.append(path)
    live=[set()for _ in children]
    for node in reversed(range(len(children))):
        for card,child in children[node].items():live[node].add(card);live[node].update(live[child])
    return edges,paths,live

def build(rows,param):
    p,k=param;assert p==2*k+1;w=(p-1).bit_length();c=Circuit()
    root=[tuple(c.new()for _ in range(w))for _ in range(p)];shift=tuple(c.new()for _ in range(w))
    for bits in root+[shift]:c.upper(bits,p-1)
    for a,b in itertools.combinations(root,2):c.clause(*[c.xor(x,y)for x,y in zip(a,b)])
    edges,paths,live=graph(rows);states=[None]*len(live);states[0]=dict(enumerate(root))
    for parent,card,child in edges:
        before=states[parent];h=before[card];c.upper(h,k-1)
        target=tuple(c.add(h,k));rotated_head=addmod(c,h,shift,p)
        after={}
        for other in sorted(live[child]):
            if other==card:bits=target
            else:
                normal=addmod(c,before[other],shift,p);touch=c.eqvec(normal,target)
                bits=tuple(c.mux(touch,x,y)for x,y in zip(rotated_head,normal))
            c.upper(bits,p-1);after[other]=bits
        states[child]=after
    schema=dict(parameter=[p,k],rows=rows,width=w,root=root,shift=shift,edges=edges,paths=paths,
        states=[[[card,bits]for card,bits in sorted(state.items())]for state in states],gates=c.gates,
        variables=c.variables,clauses=c.count,mode='shared_unknown_S_D_equals_K_minus_S_future_live_positions')
    return c,schema

def evaluate(c_or_schema,root_values):
    gates=c_or_schema.gates if isinstance(c_or_schema,Circuit)else c_or_schema['gates']
    n=c_or_schema.variables if isinstance(c_or_schema,Circuit)else c_or_schema['variables']
    truth=bytearray(n+1);truth[1]=1;covered={1}
    for variable,value in root_values.items():truth[variable]=value;covered.add(variable)
    def bit(lit):
        assert abs(lit)in covered,lit
        return bool(truth[lit])if lit>0 else not truth[-lit]
    for kind,z,args in gates:
        v=list(map(bit,args));truth[z]=all(v)if kind=='and'else v[0]^v[1]if kind=='xor'else v[1]if v[0]else v[2];covered.add(z)
    assert len(covered)==n
    return truth

def values(schema,key,shift):
    assignment={}
    for card,bits in enumerate(schema['root']):
        pos=key.index(card)
        for j,v in enumerate(bits):assignment[v]=pos>>j&1
    for j,v in enumerate(schema['shift']):assignment[v]=shift>>j&1
    return evaluate(schema,assignment)

def write(tag,c,schema):
    path=HERE/(tag+'.cnf');c.finish(path);schema['cnf_sha256']=sha(path)
    (HERE/(tag+'_schema.json')).write_text(json.dumps(schema,separators=(',',':'))+'\n');return path
