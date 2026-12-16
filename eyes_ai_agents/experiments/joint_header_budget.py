"""Joint two-break test: route the same original cards 66 and 5 in all three charts.

Use A for the ordinary header class, B for an exceptional upper header, C
for an exceptional lower header. Every branch must emit 66 then 5. All
three spend raw1 in their respective header class. If 5 started in A or
C, the lower A/C pair reads different heads at raw2 but applies the same
row. With only equal inputs afterward, card 5 remains in different slots
and cannot give the equal read at raw19. If 5 started in reserve, the upper
pair uses different banks again: only the untouched C heads can agree,
forcing a C-only suffix. Two heads on its 43-cycle cannot realize both
return distances 9 and 14 since these are neither equal nor complementary.

This leaves 5 in B. At raw2 the upper pair uses two distinct heads in B,
exhausting that bank's two readable positions. A head still disagrees with
the branch that never moved A and cannot be used again in the equal suffix.
The raw1 C read pins one of C's two heads at the same lane as B's raw1 read.
Search the remaining C head and all possible equal reads from raw3 onward.
"""
import hashlib
import json
from pathlib import Path
import numpy as np
from numba import njit
from bank_excursion_join import assign
from head_phase_layouts import ROOT,layouts,make
from double_marker_inventory import profiles_pairs


@njit
def backwards(row,labels,rows,heads):
    allowed=np.ones((83,83),np.bool_)
    for z in labels:
        reach=np.ones(83,np.bool_)
        for t in range(len(row)-1,-1,-1):
            prev=np.zeros(83,np.bool_)
            if row[t]==z:
                for h in heads:
                    prev[h]=reach[rows[h//20,h]]
            else:
                for h in range(83):
                    prev[h]=reach[rows[1,h]] or reach[rows[2,h]]
            reach=prev
        allowed[z]=reach
    return allowed


@njit
def suffix_masks(ct,rows,heads):
    future=np.ones((len(ct)+1,83,83),np.bool_)
    for z in np.unique(ct):
        for t in range(len(ct)-1,-1,-1):
            if ct[t]==z:
                future[t,z,:]=False
                for h in heads:
                    future[t,z,h]=future[t+1,z,rows[h//20,h]]
            else:
                for h in range(83):
                    future[t,z,h]=future[t+1,z,rows[1,h]] or future[t+1,z,rows[2,h]]
    return future


@njit
def dfs(t,ct,heads,rows,chart,fixed,slots,cards,pt,budget,future):
    budget[0]-=1
    if budget[0]<0:
        return -1
    if t==len(ct):
        return 1
    if len(future):
        for h in range(83):
            known=cards[chart[h]]
            if known>=0 and not future[t,known,h]:
                return 0
    z=ct[t]
    for h in heads:
        u=chart[h]
        if not fixed[u] or (slots[z]!=-1 and slots[z]!=u) or (cards[u]!=-1 and cards[u]!=z):
            continue
        was=slots[z]
        slots[z]=u
        cards[u]=z
        pt[t]=h
        new=np.empty_like(chart)
        for i,j in enumerate(rows[h//20]):
            new[j]=chart[i]
        out=dfs(t+1,ct,heads,rows,new,fixed,slots,cards,pt,budget,future)
        if out:
            return out
        if was<0:
            slots[z]=-1
            cards[u]=-1
    return 0


def screen(data,g,do_dfs=True):
    rows=np.array(make(g))
    three=rows[np.arange(3)[:,None],rows]
    # The first returned label must be in reserve, entering the matching bank.
    feasible66=np.flatnonzero((rows<60).all(axis=0))
    assert all(u>=60 and list(rows[:,u]//20)==[0,1,2] for u in feasible66)
    upper=np.asarray(data['E1'][3:25])
    first=data['E1'][1:3]
    assert first==[66,5] and data['E4'][19]==5
    assert upper[4-3]==upper[13-3] and upper[7-3]==upper[21-3]
    for v in np.flatnonzero((three<60).all(axis=0)):
        col=three[:,v]
        if v<60:
            assert (col//20==v//20).all()
            if v//20!=1:
                assert col[0]!=col[2]
        else:
            assert list(col//20)==[0,1,2]
            for bank in [0,1]:
                # After the third own-bank step no head in either header bank
                # agrees with the branch where that bank has never moved.
                assert all(rows[bank,three[bank,h]]!=h for h in range(20*bank,20*bank+20))
    maps=rows[1,three]   # all branches selected B on raw2
    fixed=maps[0]==maps[1]
    assert all(not fixed[h] for h in range(20))
    chart=np.argsort(maps[0])
    assert not fixed[chart[:20]].any()
    labels=np.unique(upper)
    stats=dict(configurations=0,single_card_pass=0,physical_fit=0,capped=0)
    sample=None
    for v in range(20,40):  # original position of 5
        k=int(three[1,v])
        if k>=60:
            continue
        assert 20<=k<40 and k!=v
        for u in feasible66:  # initial position of 66
            s=int(rows[1,u])
            if s not in (v,k):
                continue
            for other in range(40,60):
                if other==s+20:
                    continue
                heads=np.array([v,k,s+20,other])
                stats['configurations']+=1
                positions=backwards(upper,labels,rows,heads)
                dom=positions[:,maps[0]] & fixed
                dom[66,:]=False
                dom[66,u]=bool(fixed[u] and positions[66,maps[0,u]])
                dom[:,v]=False
                if not assign(dom,labels)[0]:
                    continue
                stats['single_card_pass']+=1
                if not do_dfs: continue
                slots=np.full(83,-1)
                cards=np.full(83,-1)
                slots[5]=v;cards[v]=5
                slots[66]=u;cards[u]=66
                pt=np.zeros(len(upper),dtype=int)
                budget=np.array([10000])
                hit=dfs(0,upper,heads,rows,chart,fixed,slots,cards,pt,budget,np.empty((0,0,0),np.bool_))
                if hit<0:
                    future=suffix_masks(upper,rows,heads)
                    slots[:]=-1
                    cards[:]=-1
                    slots[5]=v;cards[v]=5
                    slots[66]=u;cards[u]=66
                    budget[0]=2000000
                    hit=dfs(0,upper,heads,rows,chart,fixed,slots,cards,pt,budget,future)
                if hit<0:
                    stats['capped']+=1
                if hit==1:
                    stats['physical_fit']+=1
                    if sample is None:
                        sample=dict(u=int(u),v=v,heads=heads.tolist(),pt=pt.tolist(),slots=slots.tolist())
    return stats,sample


def plants():
    rng=np.random.default_rng(1411)
    completed=0
    for g in layouts():
        rows=np.array(make(g))
        twice=rows[np.arange(3)[:,None],rows]
        maps=rows[1,twice]
        fixed=maps[0]==maps[1]
        v=next(i for i in range(20,40) if twice[1,i]<60)
        k=int(twice[1,v])
        u=next(i for i in range(60,83) if rows[1,i]==v)
        for _ in range(40):
            heads=np.array([v,k,v+20,rng.choice([h for h in range(40,60) if h!=v+20])])
            start=np.argsort(maps[0])
            chart=start.copy()
            other=np.argsort(maps[1])
            body=[]
            for t in range(22):
                options=[h for h in heads if chart[h]==other[h]]
                if not options:
                    break
                h=rng.choice(options)
                body.append(chart[h])
                inverse=np.argsort(rows[h//20])
                chart=chart[inverse]
                other=other[inverse]
            if len(body)<22:
                continue
            body=np.array(body)
            allowed=backwards(body,np.unique(body),rows,heads)
            assert all(allowed[z,maps[0,z]] for z in body)
            # Synthetic labels are the original slot numbers.
            for future in [np.empty((0,0,0),np.bool_),suffix_masks(body,rows,heads)]:
                slots=np.full(83,-1)
                cards=slots.copy()
                slots[[u,v]]=[u,v]
                cards[[u,v]]=[u,v]
                pt=np.zeros(22,dtype=int)
                assert dfs(0,body,heads,rows,start,fixed,slots,cards,pt,np.array([2000000]),future)==1
                for entry in maps[:2]:
                    deck=np.argsort(entry)
                    for z,h in zip(body,pt):
                        assert deck[h]==slots[z]
                        deck=deck[np.argsort(rows[h//20])]
            completed+=1
            break
        if completed==12:
            break
    assert completed==12
    return completed


if __name__=='__main__':
    checked=plants()
    cp=ROOT/'data/corpus.json'
    data=json.loads(cp.read_text())['full']
    assert sum(map(len,data.values()))==1036
    upper_headers={data[p][0] for p in ('E1','W1','E2')}
    lower_headers={data[p][0] for p in ('E4','W4','E5')}
    pairs=0
    for a,b,_,_ in profiles_pairs(data):
        used=set(a+b)
        assert upper_headers-used and lower_headers-used
        if upper_headers&used and lower_headers&used:
            assert not any(upper_headers&set(t) and lower_headers&set(t) for t in (a,b))
            pairs+=1
    reports=[]
    for g in layouts():
        stats,sample=screen(data,g)
        reports.append(dict(gaps=g,stats=stats,witness=sample))
    print({k:sum(x['stats'][k] for x in reports) for k in reports[0]['stats']},flush=True)
    me=Path(__file__).resolve()
    me.with_suffix('.json').write_text(json.dumps(dict(reports=reports,plants=checked,inventory_pairs_with_both_mixed=pairs,seed=1411,coords='raw0 common reset; E1 raw[1:25) and E4 raw[1:21), retrospective',
          hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [cp,me,me.with_name('head_phase_layouts.py'),me.with_name('bank_excursion_join.py'),me.with_name('double_marker_inventory.py')]})))
