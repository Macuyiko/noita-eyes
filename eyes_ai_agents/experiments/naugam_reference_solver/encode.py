import copy,json
import bare_core,unique_core
from bare_core import HERE,ROOT,sha,digest,write,verify_clauses,decode_model

def forced(rows):
    nodes={}
    for i,row in enumerate(rows):
        for t in range(1,len(row)):
            prefix=tuple(row[1:t+1]);nodes.setdefault(prefix,[]).append(i)
    selected=[]
    for prefix,panels in sorted(nodes.items()):
        headers={rows[i][0]for i in panels}
        if len(set(prefix))<len(headers) and not set(prefix)&headers:
            selected.append(dict(prefix=list(prefix),panels=panels,distinct_nonces=len(headers)))
    return selected

def reference(z):
    c=bare_core.Circuit();c.n=z['variables'];oldvars=c.n
    n,d,s,k=z['parameter'];selected=forced(z['rows']);rows=[v['prefix']for v in selected]
    children,edges,paths=bare_core.graph(rows)
    states=[None]*len(children);root=z['root'];states[0]=root[-s:]+root[:-s] if s else root[:]
    heads=[]
    def channel(state,selectors,code,shift,forward):
        slots={(h+shift)%n:h for h in range(k)}
        for q,bits in enumerate(state):
            mismatch=[-v if code>>b&1 else v for b,v in enumerate(bits)]
            if q in slots:
                h=selectors[slots[q]];c.clause(h,*mismatch)
                if forward:
                    for b,v in enumerate(bits):c.clause(-h,v if code>>b&1 else -v)
            else:c.clause(*mismatch)
    for parent,code,child in edges:
        source=states[parent];selectors=[c.var()for _ in range(k)];heads.append(selectors);c.exactly_one(selectors)
        for h,selector in enumerate(selectors):
            for b,v in enumerate(source[h]):c.clause(-selector,v if code>>b&1 else-v)
        channel(source,selectors,code,0,False)
        state=list(source)
        for h,selector in enumerate(selectors):
            j=(h+d)%n
            if j==h:continue
            a,b=state[h],state[j]
            state[h]=tuple(c.mux(selector,y,x)for x,y in zip(a,b))
            state[j]=tuple(c.mux(selector,x,y)for x,y in zip(a,b))
        states[child]=state[-s:]+state[:-s]if s else state
        channel(states[child],selectors,code,(d+s)%n,True)
    meta=dict(base_variables=oldvars,base_clauses=z['clauses'],selected=selected,
              edges=edges,paths=paths,states=states,heads=heads,operations=c.ops,
              added_variables=c.n-oldvars,added_clauses=len(c.clauses))
    return c,meta

def build(rows,param):
    c,z=unique_core.build(rows,param);extra,meta=reference(z)
    c.clauses.extend(extra.clauses);c.n=extra.n
    z.update(reference=meta,variables=c.n,clauses=len(c.clauses))
    return c,z

def append_file(tag,path,schema):
    assert sha(path)==schema['cnf_sha256'];z=copy.deepcopy(schema);c,meta=reference(z)
    z.update(reference=meta,variables=c.n,clauses=z['clauses']+len(c.clauses))
    dest=HERE/(tag+'.cnf')
    with path.open('rb')as source,dest.open('wb')as out:
        next(source);out.write(f"p cnf {z['variables']} {z['clauses']}\n".encode())
        while block:=source.read(1024*1024):out.write(block)
        for seq in c.clauses:out.write((' '.join(map(str,seq))+' 0\n').encode())
    z['cnf_sha256']=sha(dest);(HERE/(tag+'_schema.json')).write_text(json.dumps(z,separators=(',',':'))+'\n')
    return z

def extend(z,known,key):
    out=bytearray(z['variables']+1);out[:len(known)]=known
    n,d,s,k=z['parameter'];r=z['reference'];boards=[None]*len(r['states'])
    boards[0]=key[-s:]+key[:-s]if s else key[:]
    for e,(parent,code,child)in enumerate(r['edges']):
        a=boards[parent][:];h=a.index(code);assert h<k;out[r['heads'][e][h]]=1
        j=(h+d)%n;a[h],a[j]=a[j],a[h];boards[child]=a[-s:]+a[:-s]if s else a
    for kind,y,*args in r['operations']:
        if kind=='mux':out[y]=out[args[1]]if out[args[0]]else out[args[2]]
        elif kind=='copy':out[y]=out[args[0]]
        elif kind=='or':out[y]=out[args[0]]|out[args[1]]
        else:raise ValueError(kind)
    return out

def values(z,key,words):
    old=dict(z,variables=z['reference']['base_variables'])
    return extend(z,unique_core.values(old,key,words),key)
