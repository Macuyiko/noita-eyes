"""Single-special-head first-divergence relaxation. Exact tree recursion, independent of physical shuffle geometry."""
import hashlib
import json
from functools import lru_cache
from pathlib import Path
from random import Random

here=Path(__file__).resolve().parent
src=here.parent/"data/corpus.json"
source=json.loads(src.read_bytes())
def solve(rows,start,check_caps=False):
    n=len(rows)
    full=(1<<n)-1
    end=max(map(len,rows))
    # Due[t] separates two panels immediately after update t if one emits the
    # other's next output. Prior separate histories never need to be merged.
    due=[[] for _ in range(end)]
    for i in range(n):
        for j in range(i):
            for t in range(start,min(len(rows[i]),len(rows[j]))):
                if ((t+1<len(rows[i]) and rows[j][t]==rows[i][t+1]) or
                    (t+1<len(rows[j]) and rows[i][t]==rows[j][t+1])):
                    due[t].append((1<<i)|(1<<j))
                    break
    groups=[]
    for t in range(end):
        by={}
        for i,r in enumerate(rows):
            if t<len(r):by[r[t]]=by.get(r[t],0)|(1<<i)
        groups.append(by)
    def valid(mask,t):return not any(mask&e==e for e in due[t])
    inf=10000
    @lru_cache(None)
    def cost(mask,t):
        if not mask&(mask-1) or t==end:return 0
        best=cost(mask,t+1) if valid(mask,t) else inf
        for g in groups[t].values():
            sub=g&mask
            rest=mask^sub
            if sub and rest and valid(sub,t) and valid(rest,t):
                best=min(best,sub.bit_count()+cost(sub,t+1)+cost(rest,t+1))
        return best
    bytime={}
    for t in range(start,end):
        choices={}
        for sym,sub in groups[t].items():
            rest=full^sub
            if rest and valid(sub,t) and valid(rest,t):
                k=sub.bit_count()+cost(sub,t+1)+cost(rest,t+1)
                if k<inf:choices[sym]=k
        if choices:bytime[t]=choices
        if not valid(full,t):break
    score=cost(full,start)
    def path(mask,t):
        if mask.bit_count()<2 or t==end:return []
        if valid(mask,t) and cost(mask,t)==cost(mask,t+1):return path(mask,t+1)
        for sym,g in groups[t].items():
            sub=g&mask
            rest=mask^sub
            if sub and rest and valid(sub,t) and valid(rest,t) and cost(mask,t)==sub.bit_count()+cost(sub,t+1)+cost(rest,t+1):
                return [[t,mask,sym,sub]]+path(sub,t+1)+path(rest,t+1)
        raise AssertionError("no optimum")
    witness=path(full,start) if score<inf else []
    # Direct per-panel replay, all cross-panel consecutive matches, including later ones.
    words=[[] for _ in rows]
    for t in range(start,end):
        states=[tuple(w) for w in words]
        bits=[0]*n
        for k,m,sym,sub in witness:
            if k!=t:continue
            members=[i for i in range(n) if m>>i&1]
            assert all(states[i]==states[members[0]] for i in members)
            for i in members:bits[i]=int(t<len(rows[i]) and rows[i][t]==sym)
            assert sum(1<<i for i in members if bits[i])==sub
        for i in range(n):words[i].append(bits[i])
        if score<inf:
            for i in range(n):
                for j in range(n):
                    if t<len(rows[i]) and t+1<len(rows[j]) and rows[i][t]==rows[j][t+1]:
                        assert words[i]!=words[j]
    exceptions=[]
    if check_caps:
        # All panel pairs have deadlines: two spent capped panels still in the
        # same group can never fork from each other without exceeding a cap.
        assert sum(map(len,due))==n*(n-1)//2
        from itertools import combinations
        for count in range(n+1):
            for exempt in combinations(range(n),count):
                if any(set(e)<=set(exempt) for e in exceptions):continue
                cap=full^sum(1<<i for i in exempt)
                @lru_cache(None)
                def fits(mask,t,spent):
                    if spent.bit_count()>1:return False
                    if mask.bit_count()<2:return True
                    if t==end:return False
                    if valid(mask,t) and fits(mask,t+1,spent):return True
                    for g in groups[t].values():
                        sub=mask&g;rest=mask^sub
                        if sub and rest and not sub&spent and valid(sub,t) and valid(rest,t):
                            if fits(sub,t+1,sub&cap) and fits(rest,t+1,spent&rest):return True
                    return False
                if fits(full,start,0):exceptions.append(exempt)
                fits.cache_clear()

    return dict(minimum=score,first=bytime,witness=witness,minimal_exempt_sets=exceptions)
if __name__=="__main__":
    rng=Random(1459)
    for k in range(12):
        # Five-slot private permutations, three heads, one trigger, no doubles.
        p=[3,4,0,1,2];q=[1,2,4,3,0]
        rs=[];key=rng.sample(range(5),5);actual=0
        for _ in range(4):
            deck=key.copy();line=[]
            for h in rng.choices(range(3),k=10):
                line.append(deck[h]);actual+=h==2
                perm=q if h==2 else p
                nd=deck.copy()
                for i,s in enumerate(perm):nd[s]=deck[i]
                deck=nd
            rs.append(line)
        assert solve(rs,0)["minimum"]<=actual
    rows=list(source["full"].values())
    result={str(s):solve(rows,s,True) for s in (0,1)}
    for s,r in result.items():
        print(s,r["minimum"],r["minimal_exempt_sets"],r["witness"])
    (here/"singleton_history_tree.json").write_text(json.dumps(dict(results=result,names=source["names"],coordinates="raw0 shared entry at raw0 or raw1; special reads counted across panels",controls=12,
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__))}),indent=2))
