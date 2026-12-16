"""Complete the first phase-compatible joint schedule on all nine panels."""
from itertools import combinations
from pathlib import Path
import hashlib
import json
import random
import numpy as np
from private_period_clock import edges,analyze,pack,P,reduce_rows,INV
from private_phase_pairs import shifted
from private_phase_joint import group_at,basis

HERE=Path(__file__).resolve().parent

def main():
    source=HERE.parent/'data/corpus.json'
    prior=HERE/'private_unit_clock.json'
    joint=HERE/'private_phase_joint.json'
    d=json.loads(source.read_bytes())['full']
    assert sum(map(len,d.values()))==1036
    w=json.loads(prior.read_bytes())['registered']
    lp=edges(d,w)
    r=json.loads(joint.read_bytes())['records']
    period=next(int(n) for n,v in r.items() if v['first'])
    live=r[str(period)]['first'][0]
    off=live['east_offset']
    ph={'W1':0,**live['west'],'W4':off,**{p:(off+a)%period for p,a in live['east'].items()}}
    for p in set(d)-set(ph):ph[p]=ph['E4']
    b,parts,coll=analyze(shifted(lp,ph),period)
    assert coll is None and b.shape[1]==2
    rng=random.Random(1676)
    fits=[]
    considered=[]
    for coeff in [np.array([1,a]) for a in range(P)]+[np.array([0,1])]:
        if any(len({(p,int(vec@coeff)%P) for (p,c),vec in part.items()})!=len(part) for part in parts):
            continue
        steps=(b@coeff%P).tolist()
        key=pack(d,parts,steps,coeff,rng)
        considered.append(dict(direction=coeff.tolist(),packed=bool(key)))
        if not key:continue
        pos=[0]
        for t in range(max(map(len,d.values()))+period):
            pos.append((pos[-1]+steps[t%period])%P)
        # Reconstruct each deck at its own raw zero from the absolute chart.
        roots={};decoded={};heads=set()
        for p,row in d.items():
            root=[None]*P
            for card,v in key['charts'][p].items():
                root[(v-pos[ph[p]])%P]=card
            assert sorted(root)==list(range(P))
            deck=root.copy();plain=[]
            for t,card in enumerate(row):
                h=deck.index(card)
                plain.append(h)
                amt=steps[(ph[p]+t)%period]
                deck=deck[amt:]+deck[:amt]
            # Independent encryption in closed form.
            assert [root[(v+pos[t+ph[p]]-pos[ph[p]])%P] for t,v in enumerate(plain)]==row
            roots[p]=root;decoded[p]=plain;heads.update(plain)
        assert all(decoded[p][t]==decoded[q][s] for (p,c),t,(q,f),s in lp)
        keydata=dict(steps=steps,roots=roots,phases=ph)
        fits.append(dict(key=keydata,sha256=hashlib.sha256(json.dumps(keydata,sort_keys=True).encode()).hexdigest(),decoded=decoded,head_count=len(heads)))
    assert fits
    # Positive control for the inter-cluster clock rotation. Generate the same
    # time links under independent physical decks, independent phases and a
    # single clock. Both projected kernels must retain its physical advances.
    rng=random.Random(1677)
    n=11; offsets={p:rng.randrange(n) for p in d};offsets['W1']=0;offsets['W4']=4
    steps=[rng.randrange(P) for _ in range(n)]
    decks={p:rng.sample(range(P),P) for p in d}
    pos=[0]
    for t in range(160):pos.append((pos[-1]+steps[t%n])%P)
    parent={}
    def root(x):
        parent.setdefault(x,x)
        if x!=parent[x]:parent[x]=root(parent[x])
        return parent[x]
    for (p,c),t,(q,f),s in lp:parent[root((p,t))]=root((q,s))
    h={root(u):rng.randrange(37) for u in list(parent)}
    def emit(p,t):return decks[p][(h[root((p,t))]+pos[t+offsets[p]])%P]
    def planted(names,ids,anchor):
        ls=edges({p:d[p] for p in names},[w[k] for k in ids])
        plant=[((p,emit(p,t)),t,(q,emit(q,s)),s) for (p,c),t,(q,f),s in ls]
        return group_at(plant,{p:(offsets[p]-offsets[anchor])%n for p in names},n)
    _,wn,wb=planted(('W1','E1','E2'),(0,2,6,7,8),'W1')
    ee,en,_=planted(('W4','E4','E5'),(1,3,4,5),'W4')
    eb=np.roll(wb,-offsets['W4'],axis=0)
    common=basis(ee@eb%P,wb.shape[1])
    kernel=wb@common%P
    assert np.all(np.any(wn@kernel%P,axis=1)) and np.all(np.any(en@(eb@common%P)%P,axis=1))
    assert len(reduce_rows(np.vstack((kernel.T,steps)),INV,P))==kernel.shape[1]
    result=dict(period=period,considered=considered,fits=fits,plant_key_sha256=hashlib.sha256(json.dumps([steps,offsets,decks],sort_keys=True).encode()).hexdigest(),
                scope='All raw 1036 cells, named N1674 nine equal-input windows plus all literal body openings tied, private phases and roots, prior exposure, no head cap.',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,prior,joint,Path(__file__),HERE/'private_phase_joint.py',HERE/'private_period_clock.py')})
    Path(__file__).with_suffix('.json').write_text(json.dumps(result))
    print(period,ph,considered,[(x['head_count'],len(set(x['key']['steps']))) for x in fits])
if __name__=='__main__':main()
