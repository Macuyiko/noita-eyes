from pathlib import Path
import sys,json,time,hashlib
from collections import Counter,defaultdict
from pysat.solvers import Solver
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'r3_schedule_learning'))
from learn import Schedule,N,ALL,bits,load_corpus
# Body-offset coordinates. Complete aligments within the tested prefix.
SPANS=((7,33,8,32,33),(7,67,8,65,33),(6,68,7,71,33))
def read(path):
    return [tuple(map(int,l.split())) for l in path.read_text().splitlines()]

def chart_with_ties(E,z,spans):
    roots=[ALL]*N;tables=[];allowed=[]
    for r,path in zip(E.rows,E.paths):
        word=[int(n in z) for n in path]
        origin=tuple(range(N));trace=[]
        for c,flag in zip(r,word):
            trace.append(origin)
            root=sum(1<<o for o in (origin[:1] if flag else origin[1:E.k]))
            roots[c]&=root
            if not roots[c]:return None
            origin=tuple(origin[p] for p in E.pre[flag])
        tables.append(trace)
    graph=defaultdict(list)
    for a,x,b,y,l in spans:
        for j in range(l):
            u,v=E.rows[a][x+j],E.rows[b][y+j]
            L,R=tables[a][x+j],tables[b][y+j]
            f=[R[L.index(q)] for q in range(N)]
            g=[L[R.index(q)] for q in range(N)]
            graph[u].append((v,f));graph[v].append((u,g))
    components=[];remaining=set(graph)
    for root in sorted(graph):
        if root not in remaining:continue
        todo=[root];seen={root}
        for c in todo:
            for u,_ in graph[c]:
                if u not in seen:seen.add(u);todo.append(u)
        remaining-=seen
        options=[]
        for position in bits(roots[root]):
            d={root:position}
            used=1<<position
            for c in todo:
                good=True
                for u,f in graph[c]:
                    p=f[d[c]]
                    if u not in d:
                        if used>>p&1 or not roots[u]>>p&1:good=False;break
                        d[u]=p;used|=1<<p
                    elif d[u]!=p:good=False;break
                if not good:break
            else:options.append((used,d))
        if not options:return None
        components.append(options)
    components.sort(key=len)
    def pack(i,used,known):
        if i==len(components):
            remaining=[(c,roots[c]&~used) for c in range(N) if c not in known]
            deck,conflict=E.matching([m for c,m in remaining])
            if deck is None:return
            result=[-1]*N
            for c,p in known.items():result[p]=c
            for p,j in enumerate(deck):
                if j>=0:result[p]=remaining[j][0]
            assert sorted(result)==list(range(N))
            return result
        for mask,coords in components[i]:
            if not mask&used and (r:=pack(i+1,used|mask,known|coords)) is not None:return r
    return pack(0,0,{})

def verify(key,E,spans):
    out=[]
    for r in E.rows:
        deck=key[:];word=[]
        for c in r:
            h=deck.index(c);assert h<E.k
            word.append(h);deck=[deck[p] for p in E.pre[h==0]]
        out.append(word)
    assert all(out[a][x:x+l]==out[b][y:y+l] for a,x,b,y,l in spans)
    return out

def run(i,tag,cap):
    s=37
    if tag=='eyes':
        rows=read(HERE/'eyes.in');jobs=read(HERE/'eyes.jobs')
    else:rows=read(HERE/(tag+'.in'));jobs=read(HERE/(tag+'.jobs'))
    _,_,k,*G=next(j for j in jobs if j[0]==i and j[1]==s)
    rows=[r[1:] for r in rows]
    E=Schedule(rows,k,s,G)
    seed=set(E.local())
    extra=[]
    for a,x,b,y,l in SPANS:
        for j in range(l):
            u,v=E.paths[a][x+j],E.paths[b][y+j]
            extra.extend(((-u,v),(u,-v)))
    seed.update(extra)
    if tag!='eyes':
        known=next(row for row in json.loads((HERE/'plants.json').read_text()) if row['tag']==tag)
        planted=set()
        for row,path in zip(known['heads'],E.paths):
            planted.update(n if h==0 else -n for n,h in zip(path,row))
        assert all(any(lit in planted for lit in clause) for clause in seed)
        witness=chart_with_ties(E,{e for e in planted if e>0},SPANS)
        assert witness is not None
        assert verify(witness,E,SPANS)==known['heads'] or verify(known['key'],E,SPANS)==known['heads']
    start=time.monotonic()
    used=Counter()
    answer=None
    with Solver(name='cadical195',bootstrap_with=seed) as solver:
        for it in range(cap):
            solver.conf_budget(8000);status=solver.solve_limited()
            if status is not True:
                why='unsat' if status is False else 'conflict_cap';break
            z={l for l in solver.get_model() if l>0}
            key,cuts=E.clauses(z,True)
            if key is not None:
                answer=chart_with_ties(E,z,SPANS)
                if answer is not None:
                    verify(answer,E,SPANS);why='physical_key';break
                # Here we know the whole schedule fails all equal heads.
                cuts=[tuple(-l if l in z else l for l in range(1,len(E.emit)))]
                used['equal_head_conflict']+=1
            else:used['base_deck_conflict']+=1
            new=set(cuts)-seed
            assert new
            if tag!='eyes':assert all(any(l in planted for l in c) for c in new)
            seed.update(new);solver.append_formula(new)
        else:why='schedule_cap'
    result=dict(family=i,s=s,k=k,tag=tag,status=why,iterations=it+1,cuts=dict(used),seconds=time.monotonic()-start,deck=answer)
    (HERE/f'exact_{tag}{i}.json').write_text(json.dumps(result,indent=2))
    print(result,flush=True)

if __name__=='__main__':run(int(sys.argv[1]),sys.argv[2],int(sys.argv[3]))
