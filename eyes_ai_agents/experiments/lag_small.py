from lag_pair import *
def graph():
    V=list(pairs(D));ties=[];nodes=V+[(k,len(r))for k,r in D.items()]
    for n,(k,i,l,j,m) in windows.items():
        for t in range(int(n=='W1S'),m):ties.append(((k,i+t),(l,j+t)))
    _,_,prefix=make(D)
    ties.extend((x,y)for x,y in prefix if D[x[0]][x[1]]==D[y[0]][y[1]])
    action=group(V,ties)
    root=group(nodes,ties+[(step(x),step(y))for x,y in ties]+prefix)
    acts=sorted(set(action.values()))
    src={a:root[a]for a in acts};dst={a:root[step(a)]for a in acts}
    out=defaultdict(list);inc=defaultdict(list)
    for a in acts:out[src[a]].append(a);inc[dst[a]].append(a)
    special={action['W1',i] for i in [32,33,63]}
    return nodes,action,root,acts,src,dst,out,inc,special
nodes,action,root,acts,src,dst,out,inc,special=graph()
def paths(cuts):
    starts=set(root.values())-{dst[a]for a in acts if a not in cuts}
    seen=set();res=[]
    for v in sorted(starts):
        chain=[]
        while v not in seen:
            chain.append(v);seen.add(v)
            y=set(out[v])-cuts
            if not y:break
            assert len(y)==1
            v=dst[y.pop()]
        res.append(chain)
    return res,set(root.values())-seen
def diagnostics():
    print(special)
    for v in sorted(set(root.values())):
        if len(inc[v])>1 or len(out[v])>1:print(v,inc[v],out[v])
    cuts=special|{a for a in acts if len(out[src[a]])>1 or len(inc[dst[a]])>1}
    r,s=paths(cuts)
    print(len(cuts),len(s),[(p[0],len(p)) for p in r])
Z=charts(D)
I=list(range(83))
def rel(v):
    x=root[v]
    if v==x or v[1]==x[1]:return I
    return [Z[v][Z[x].index(i)]for i in I]
def makeplan(cuts):
    chains,miss=paths(cuts)
    assert not miss
    maps={};piece={};obs=[];incoming=[]
    for j,ch in enumerate(chains):
        R=I
        for t,v in enumerate(ch):
            maps[v]=R;piece[v]=(j,t)
            for a in out[v]:
                c=R.index(rel(a).index(D[a[0]][a[1]]))
                obs.append((j,c,t,a))
            if t+1<len(ch):
                a,=set(out[v])-cuts
                L=rel(a);U=rel(step(a))
                R=[U.index(L[c])for c in R]
                assert ch[t+1]==dst[a]
    for v,a in action.items():
        maps[v]=[rel(v)[c]for c in maps[root[v]]]
        if a in cuts:
            b=step(v);j,t=piece[root[b]]
            c=maps[root[b]].index(rel(b).index(D[v[0]][v[1]]))
            incoming.append((j,c,t))
    for k,r in D.items():
        v=k,len(r);maps[v]=[rel(v)[c]for c in maps[root[v]]]
    return chains,maps,piece,obs,set(incoming)
def schedule(extra):
    cuts=special.copy()
    for e in [inc,out]:
        for q in e.values():
            order=sorted(set(q)-cuts)
            if ('E3',3) in order:order.reverse()
            cuts.update(order[1:])
    cuts.update(extra)
    return cuts
def describe(cuts):
    chains,maps,piece,obs,incoming=makeplan(cuts)
    for j,ch in enumerate(chains):
        counts=Counter(c for i,c,t,a in obs if i==j)
        print(ch[0],len(ch),dict(Counter(counts.values())),[(a,counts[c])for i,c,t,a in obs if i==j and a in cuts],[(t,counts[c])for i,c,t in incoming if i==j])
def tuned():
    cuts=schedule([])
    cuts.remove(('E4',10));cuts.add(('E3',10))
    for k,lo,hi in [('E1',30,79),('E4',32,67),('E5',36,90),('W3',38,88),('W2',30,80),('E3',58,88)]:
        def score(t):
            q=cuts|{(k,t)}
            chains,_,_,obs,_=makeplan(q)
            counts=Counter((i,c)for i,c,u,a in obs)
            return sum(4**(v-2) for v in counts.values() if v>=3)+sum(counts[i,c] for i,c,u,a in obs if a in q)
        cuts.add((k,min(range(lo,hi),key=score)))
    return cuts
def export(cuts):
    chains,_,_,obs,incm=makeplan(cuts)
    G=defaultdict(list)
    for i,c,t,a in obs:G[i,c].append(t+100*int(a in cuts))
    print(len(cuts),sorted(cuts))
    print('singles',Counter(len(r)for r in G.values()))
    lines=[str(38-len(cuts))]
    for (i,c),r in G.items():
        if len(r)>1:lines.append(' '.join(map(str,[i,len(r)]+r)))
    Path('tmp/lag_small.in').write_text('\n'.join(lines))
from functools import cache
rel=cache(rel)
base=schedule([('E1',44),('E3',77),('E4',57),('E5',54),('W2',57),('W3',51)])
base.remove(('E4',10));base.add(('E3',10))
def options(O,cuts):
    chains,maps,piece,obs,incoming=makeplan(cuts)
    S=set(I)-O-{(i-1)%83 for i in O}
    opts=defaultdict(lambda:set(I))
    for j,c,t,a in obs:opts[j,c]&={(i+t)%83 for i in (S if a in cuts else O)}
    for j,c,t in incoming:opts[j,c]-={(i+t)%83 for i in O}
    return opts
def layouts():
    return sorted(set(tuple(sorted(map(int,r.split()[2:])))for r in Path('tmp/lag_small.out').read_text().splitlines()if int(r.split()[1])==10))
base.remove(('E2',37))

def combine(O,cuts,rng):
    chains,maps,piece,obs,incoming=makeplan(cuts)
    opts=options(O,cuts)
    if not all(opts.values()):return
    keys=sorted(cuts-{('E2',38)})
    def tag(a):return ('E2',73) if a==('E2',38) else a
    domains={a:set(I)for a in keys}
    for j,c,t,a in obs:
        if a in cuts:domains[tag(a)]&={(x-t)%83 for x in opts[j,c]}
    if not all(domains.values()):return
    for attempt in range(80):
        key={};H=O.copy()
        for a in sorted(keys,key=lambda a:len(domains[a])):
            q=sorted(domains[a]-H)
            if not q:break
            key[a]=rng.choice(q);H.add(key[a])
        if len(H)!=37:continue
        ranges=opts.copy()
        for j,c,t,a in obs:
            if a in cuts:ranges[j,c]=ranges[j,c]&{(key[tag(a)]+t)%83}
        for j,c,t in incoming:ranges[j,c]=ranges[j,c]-{(i+t)%83 for i in H}
        if not all(ranges.values()):continue
        assigned=[{}for _ in chains]
        def match(j,c,seen):
            q=assigned[j]
            for x in sorted(ranges[j,c]-seen):
                if x not in q:q[x]=c;return True
            for x in sorted(ranges[j,c]-seen):
                seen.add(x)
                if match(j,q[x],seen):q[x]=c;return True
            return False
        if not all(match(j,c,set()) for j,c in sorted(ranges,key=lambda v:len(ranges[v]))):continue
        for q in assigned:
            free=sorted(set(I)-set(q.values()))
            for i in I:
                if i not in q:q[i]=free.pop()
        decks={}
        for v in nodes:
            j,t=piece[root[v]]
            decks[v]=[maps[v][assigned[j][(i+t)%83]]for i in I]
        rows={h:[(i-1)%83 for i in I]for h in O}
        head={v:decks[v].index(D[v[0]][v[1]])for v in action}
        prev=head['W1',32]
        if prev==head['W1',62]:continue
        for v,a in action.items():
            h=head[v];assert h in H
            p=[decks[step(v)].index(c)for c in decks[v]]
            assert p[h]not in H
            code=-1 if a==('E2',38)else h
            assert rows.setdefault(code,p)==p
        return dict(H=sorted(H),deck=decks['E1',1],rows=rows,override=[prev,head['W1',33]],ordinary=sorted(O),cuts=sorted(cuts))
def tryfit():
    rng=random.Random(2232)
    ch,_,_,obs,_=makeplan(base)
    seen=set()
    for v in layouts():
        v=min(tuple(sorted((i-x)%83 for i in v))for x in v)
        if v in seen:continue
        seen.add(v);O=set(v)
        opts=options(O,base)
        fail=[[a for j,c,t,a in obs if (j,c)==q]for q,w in opts.items()if not w]
        if len(fail)!=1:continue
        for k,t in fail[0]:
            if k not in ('E3','W3','W2','E5','E4','E1') or t<27:continue
            a=next(a for a in base if a[0]==k and a[1]>30)
            cuts=base-{a}|{(k,t)}
            if k=='E4' and t>=68 or t>82 or t< len(D[k])-83:continue
            key=combine(O,cuts,rng)
            if key:
                print(v,a,(k,t));Path('tmp/lag_small.json').write_text(json.dumps(key));return
    print('tried',len(seen))
def rebuild():
    cuts=base-{('W2',57)}|{('W2',45)}
    O={0,2,4,8,11,28,36,43,49,54,60,64,67,71,73}
    return combine(O,cuts,random.Random(2232))
if __name__=='__main__':
    assert json.loads(json.dumps(rebuild()))==json.loads(Path(__file__).with_suffix('.json').read_text())

