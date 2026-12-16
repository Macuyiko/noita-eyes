"""Shared read-set BDD and exact raw2 origin channels on the N1019 physical circuit."""
from pathlib import Path
import hashlib,itertools,json,random,sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(HERE.parent/'naugam_irregular_joint'))
from build import Formula,equal,sha,shapes
def masks():
    groups={}
    for sig,H in shapes():
        groups[sig]=[frozenset((p-q)%83 for p in range(83) if H>>p&1) for q in range(83) if H>>q&1]
    return dict(broad=[h for g in groups.values() for h in g],focused=groups[(1,1,38)])
def bdd(f,enabled,allowed,witness):
    order=[i*41%83 for i in range(83)]
    # After processing a suffix, every distinct prefix maps to its Boolean continuation.
    table={sum(1<<(82-i) for i,p in enumerate(order) if p in m):1 for m in allowed}
    nodes=[];truth={0:False,1:True};ids={}
    for p in reversed(order):
        grouped={}
        for bits,node in table.items():grouped.setdefault(bits>>1,[0,0])[bits&1]=node
        table={}
        for pre,(lo,hi) in grouped.items():
            if lo==hi:table[pre]=lo;continue
            triple=(p,lo,hi)
            if triple not in ids:
                idx=len(nodes)+2;ids[triple]=idx
                truth[idx]=truth[hi if p in witness else lo]
                nodes.append(triple)
            table[pre]=ids[triple]
    def literal(node,positive):
        if node<2:return bool(node)==positive
        return variables[node] if positive else -variables[node]
    def add(*parts):
        if any(v is True for v in parts):return
        f.add(*(v for v in parts if v is not False))
    variables={}
    for idx,(p,lo,hi) in enumerate(nodes,2):
        y=variables[idx]=f.var(truth[idx]);x=enabled[p]
        for guard,n in [(x,lo),(-x,hi)]:
            add(guard,-y,literal(n,True));add(guard,y,literal(n,False))
    f.add(variables[table[0]])
    return nodes,table[0]
def default(r):
    p=(r+8)%83
    return ((33 if p==0 else 0 if p==33 else p)+8)%83
def source():
    data=json.loads((ROOT/'data/corpus.json').read_text());actual=[data['full'][n] for n in data['names']]
    H=masks()['focused'][17];rng=random.Random(102000)
    r=rng.choice([v for v in range(83) if v not in (25,75) and default(v) in H])
    key=rng.sample(range(83),83)
    for p,c in [(75,66),(r,5)]:
        j=key.index(c);key[p],key[j]=key[j],key[p]
    starts=rng.sample(sorted(H-{75,42,r,(r-33)%83}),9)
    rows=[];words=[]
    for h,row in zip(starts,actual):
        deck=key.copy();word=[h,0,default(r)]+rng.choices(sorted(H),k=len(row)-3);out=[]
        for v in word:
            out.append(deck[v]);j=(v+33)%83;deck[v],deck[j]=deck[j],deck[v];deck=deck[-8:]+deck[:-8]
        assert out[1:3]==[66,5] and word[2]!=8
        words.append(word);rows.append(out)
    return actual,rows,(key,words,H)
def build(tag,rows,allowed,truth):
    key,words,H=truth if truth else ([0]*83,None,allowed[0])
    path=HERE/(tag+'.cnf'); viable=sorted(set.union(*map(set,allowed)))
    assert all(r[1:3]==[66,5] for r in rows) and len({r[0] for r in rows})==9
    with path.open('w+',encoding='ascii',newline='\n') as stream:
        stream.write(' '*79+'\n');f=Formula(stream,truth is not None)
        root=[f.bits(v) for v in key]
        for bits in root:
            for v in range(83,128):f.add(*[-x for x in equal(v,bits)])
        for a,b in itertools.combinations(range(83),2):
            dif=[]
            for k,(x,y) in enumerate(zip(root[a],root[b])):
                d=f.var(((key[a]^key[b])>>k)&1);dif.append(d)
                f.add(-d,x,y);f.add(-d,-x,-y)
            f.add(*dif)
        for v in equal(66,root[75]):f.add(v)
        enabled=[f.var(p in H) for p in range(83)]
        nodes,top=bdd(f,enabled,allowed,H)
        locations=[]
        for r,bits in enumerate(root):
            x=f.var(key[r]==5);locations.append(x)
            match=equal(5,bits)
            for v in match:f.add(-x,v)
            f.add(x,*[-v for v in match]);f.add(-x,enabled[default(r)])
        for i,row in enumerate(rows):
            deck=key.copy();state=root
            for t,c in enumerate(row):
                hs=[0] if t==1 else viable
                htrue=words[i][t] if truth else -1
                select={h:f.var(h==htrue) for h in hs};f.unique(list(select.values()))
                if t==0:opening=select
                if t==2:
                    for r,x in enumerate(locations):
                        h=(r-33)%83;exc=opening.get(h)
                        usual=select.get(default(r));different=select.get(default(h))
                        f.add(-x,*([exc] if exc else []),*([usual] if usual else []))
                        if exc:f.add(-x,-exc,*([different] if different else []))
                for p,s in select.items():
                    f.add(-s,enabled[p])
                    for v in equal(c,state[p]):f.add(-s,v)
                    f.add(s,*[-v for v in equal(c,state[p])])
                for p in range(83):
                    if p not in select:f.add(*[-v for v in equal(c,state[p])])
                if t+1==len(row):break
                if truth:
                    j=(htrue+33)%83;deck[htrue],deck[j]=deck[j],deck[htrue]
                child=[None]*83
                for p,old in enumerate(state):
                    active=select.get(p);passive=select.get((p-33)%83)
                    if not(active or passive):child[(p+8)%83]=old;continue
                    new=child[(p+8)%83]=f.bits(deck[p])
                    guards=[s for s in [active,passive] if s]
                    for k,(u,v) in enumerate(zip(old,new)):
                        f.add(*guards,-u,v);f.add(*guards,u,-v)
                        if active:
                            w=state[(p+33)%83][k];f.add(-active,-w,v);f.add(-active,w,-v)
                        if passive:f.add(-passive,v if c>>k&1 else -v)
                    if passive:f.add(passive,*[-v for v in equal(c,new)])
                state=child
                if truth:deck=deck[-8:]+deck[:-8]
        stream.seek(0);stream.write(f'p cnf {f.n} {f.m}'.ljust(79))
    return dict(variables=f.n,clauses=f.m,cnf_sha256=sha(path),bdd_nodes=len(nodes),top=top,input_sha256=hashlib.sha256(bytes(sum(rows,[]))).hexdigest())
if __name__=='__main__':
    actual,plant,truth=source();record={}
    for mode,allowed in masks().items():
        assert len(set(allowed))==len(allowed)
        for name,rows,values in [('control',plant,truth),('actual',actual,None)]:
            tag=mode+'_'+name;record[tag]=build(tag,rows,allowed,values)
    (HERE/'inputs.json').write_text(json.dumps(record,indent=2))
