"""Extend the folded two-panel action and explicitly replay bounded-delay constraints."""
from pathlib import Path
import hashlib
import json
from crib_forced_bigrams import ct, mead, waite, letters, guarded_plant

here=Path(__file__).resolve().parent
def realize(texts,rows,group):
    par=[]
    edge=[]
    def node():
        i=len(par)
        par.append(i)
        edge.append([-1]*4)
        return i
    def find(i):
        while i!=par[i]:
            par[i]=par[par[i]]
            i=par[i]
        return i
    def step(i,k):
        i=find(i)
        if edge[i][k]<0:
            j=node()
            edge[i][k]=j
            edge[j][k^1]=i
        return find(edge[i][k])
    def join(u,v):
        todo=[(u,v)]
        while todo:
            u,v=map(find,todo.pop())
            if u==v:continue
            par[v]=u
            for k,y in enumerate(edge[v]):
                x=edge[u][k]
                if y>=0 and x>=0:todo.append((x,y))
                elif y>=0:edge[u][k]=y
    heads={c:node() for c in letters}
    base=[]
    for txt,vals in zip(texts,rows):
        checkpoint=len(txt)//2
        roots={}
        for i,(c,label) in enumerate(zip(txt,vals,strict=True)):
            u=heads[c]
            if i>=checkpoint:
                for ch in reversed(txt[checkpoint:i]):u=step(u,2*int(ch in group)+1)
            else:
                for ch in txt[i:checkpoint]:u=step(u,2*int(ch in group))
            if label in roots:join(u,roots[label])
            else:roots[label]=u
        base.append(roots)
    assert len({find(x) for x in heads.values()})==len(heads)
    for roots in base:assert len({find(x) for x in roots.values()})==len(roots)
    # Record every possible two-letter update before completing either row.
    # Missing edges lead to fresh vertices, so no additional head hits are made.
    patterns=[]
    doubles=[]
    for ch,u in heads.items():
        v=step(u,2*int(ch in group))
        for end,w in heads.items():
            if find(w)==v:doubles.append(ch+end)
        for bit in (0,1):
            q=step(v,2*bit)
            for end,w in heads.items():
                if find(w)==q:patterns.append([ch,bit,end])
    live=[i for i in range(len(par)) if par[i]==i]
    ids={u:i for i,u in enumerate(live)}
    def idx(u):return ids[find(u)]
    # Add a single lag-two hit and check its entire deterministic/injective
    # closure, preserving all prior observations and the universal lag-one guard.
    # Each successful quotient extends to permutations on a finite larger set.
    adj=[[idx(v) if v>=0 else -1 for v in edge[u]] for u in live]
    guard={idx(step(u,2*int(c in group))) for c,u in heads.items()}
    tags=[[0,0,0,0] for u in live]
    for i,(c,u) in enumerate(heads.items()):tags[idx(u)][0]=1<<i
    for j,roots in enumerate(base):
        for label,u in roots.items():tags[idx(u)][j+1]=1<<label
    for u in guard:tags[u][3]=1
    def admits(a,b):
        parent={}
        changed={}
        changed_tags={}
        def rep(x):
            while x in parent:x=parent[x]
            return x
        todo=[(a,b)]
        while todo:
            x,y=map(rep,todo.pop())
            if x==y:continue
            xx,yy=changed_tags.get(x,tags[x]),changed_tags.get(y,tags[y])
            tt=[v|w for v,w in zip(xx,yy)]
            if (tt[0] and tt[3]) or any(t & (t-1) for t in tt[:3]):return False
            changed_tags[x]=tt
            parent[y]=x
            ex,ey=changed.get(x,adj[x]),changed.get(y,adj[y])
            merged=list(ex)
            for k,(v,w) in enumerate(zip(ex,ey)):
                if v>=0 and w>=0:todo.append((v,w))
                elif w>=0:merged[k]=w
            changed[x]=merged
        return True
    allowed=[]
    for ch,u in heads.items():
        v=idx(step(u,2*int(ch in group)))
        for bit in (0,1):
            q=adj[v][2*bit]
            for end,w in heads.items():
                if admits(q,idx(w)):allowed.append([ch,bit,end])
    n=len(live)
    heads={c:idx(u) for c,u in heads.items()}
    moves=[]
    for k in (0,2):
        p=[-1 if edge[u][k]<0 else idx(edge[u][k]) for u in live]
        fill=iter(sorted(set(range(n))-set(p)))
        p=[next(fill) if x<0 else x for x in p]
        assert sorted(p)==list(range(n))
        moves.append(p)
    decks=[]
    for txt,vals,roots in zip(texts,rows,base):
        deck=[-1]*n
        for label,u in roots.items():deck[idx(u)]=label
        fill=iter(sorted(set(range(n))-set(vals)))
        deck=[next(fill) if c<0 else c for c in deck]
        for ch in reversed(txt[:len(txt)//2]):deck=[deck[j] for j in moves[int(ch in group)]]
        decks.append(deck[:])
        for ch,label in zip(txt,vals):
            assert deck[heads[ch]]==label
            new=deck[:]
            for i,j in enumerate(moves[int(ch in group)]):new[j]=deck[i]
            deck=new
    check2=[]
    check1=[]
    for x,u in heads.items():
        v=moves[int(x in group)][u]
        for z,w in heads.items():
            if v==w:check1.append(x+z)
            for g in (0,1):
                if moves[g][v]==w:check2.append([x,g,z])
    assert sorted(check1)==sorted(doubles) and sorted(check2)==sorted(patterns)
    return dict(n=n,forced_lag1=doubles,forced_lag2=patterns,allowed_lag2=allowed,heads=heads,rows=moves,decks=decks)

result={g:realize((mead,waite),ct,g) for g in ("ent","enw")}
for group in result:
    vals=guarded_plant(0,group)
    physical=realize((mead,waite),vals,group)
    assert not physical["forced_lag1"]
    for txt,data in zip((mead,waite),vals):
        for i in range(len(txt)-2):
            if data[i]==data[i+2]:
                assert [txt[i],int(txt[i+1] in group),txt[i+2]] in physical["allowed_lag2"]
result["scope"]="Exact exposed Mead and Waite assignments, independent initial decks, common two arbitrary shuffles. Lag2 signature (first character, middle shuffle bit, final character). Slot counts are construction sizes. Universal guard over 30 named characters. Extra labels allowed."
result["hashes"]={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (here.parent/"data/corpus.json",here/"mead_class_screen.md",here/"crib_forced_bigrams.py",Path(__file__))}
Path(__file__).with_suffix(".json").write_text(json.dumps(result))
print([(g,result[g]["n"],result[g]["forced_lag1"],result[g]["forced_lag2"]) for g in ("ent","enw")])
print([(g,len(result[g]["allowed_lag2"])) for g in ("ent","enw")])
