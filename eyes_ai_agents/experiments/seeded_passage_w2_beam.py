"""Beam of W2 shuffle paths; each retained prefix has a complete common deck."""
import hashlib
import json
from pathlib import Path
import random

import seeded_passage_tied_completion as tied
from seeded_passage_tied_completion import base

def fit(data,deck,rows,cls):
    ends={'E1':50,'W1':57,'E2':62}
    dom,root,heads=base.train(data,deck,ends,rows,cls,'classes')
    def state(k,i):
        q=list(range(83))
        for h in heads[k][:i-1]:q=[rows[cls[h]][s] for s in q]
        return q
    a,b=state('W1',30),state('E2',35)
    inv=sorted(range(83),key=b.__getitem__)
    mp=[inv[s] for s in a]
    links=[(c,d,mp) for c,d in zip(data['W1'][30:57],data['E2'][35:62])]
    return tied.components(dom,links),root,heads

def search(seq,groups,root,rows,cls):
    index={c:i for i,g in enumerate(groups) for c in g[0][1]}
    beam=[(groups,root,list(range(83)),len(base.replay(seq,root,rows,cls)))]
    best=(beam[0][3],root)
    calls=caps=dropped=0
    for t,c in enumerate(seq):
        children=[]
        for gs,r,q,length in beam:
            i=index[c]
            byclass={}
            for option in gs[i]:
                j=cls[q[option[1][c]]]
                if j>=0:byclass.setdefault(j,[]).append(option)
            for j,opts in byclass.items():
                sub=gs.copy()
                sub[i]=opts
                if length>t and cls[q[r[c]]]==j:
                    nr=r
                    span=length
                else:
                    calls+=1
                    status,_,nr=tied.solve(sub,[],rows,cls,1000)
                    if status=='unknown':caps+=1
                    if nr is None:continue
                    span=len(base.replay(seq,nr,rows,cls))
                    assert span>t
                if span>best[0]:best=span,nr
                if span==len(seq):break
                children.append((sub,nr,[rows[j][v] for v in q],span))
            if best[0]==len(seq):break
        if not children or best[0]==len(seq):break
        children.sort(key=lambda child:-child[3])
        dropped+=max(0,len(children)-16)
        beam=children[:16]
    return dict(width=best[0],root=best[1],pack_calls=calls,pack_caps=caps,dropped=dropped)

def main():
    data=json.loads(base.SRC.read_bytes())['full']
    alt=base.HERE/'seeded_passage_alternate_schedule.json'
    new=json.loads(alt.read_bytes())['trials'][-1]['witness']['deck']
    original=json.loads(base.H5.read_bytes())['results']['27']['full']
    key=json.loads(base.SYNC.read_bytes())['witness']
    gen=base.rng(int(key['seed']))
    rows=[base.shuffled(83,gen) for _ in range(3)]
    cls=key['classes']
    seq=data['W2'][1:]
    out={}
    for name,deck in [('original',original),('alternate',new)]:
        gs,root,heads=fit(data,deck,rows,cls)
        # Permute the unobserved labels so the solver's initial witness is not the planting deck.
        pr=random.Random(2047)
        seen={c for k,hs in heads.items() for c in data[k][1:1+len(hs)]}
        free=sorted(set(range(83))-seen)
        plant=root.copy()
        slots=[root[c] for c in free]
        pr.shuffle(slots)
        for c,h in zip(free,slots):plant[c]=h
        start=base.replay(seq[:2],plant,rows,cls)
        assert len(start)==2
        synthetic=base.encrypt(start+[pr.choice([i for i in range(83) if cls[i]>=0]) for _ in seq[2:]],plant,rows,cls)
        for kind,s in [('plant',synthetic),('target',seq)]:
            r=search(s,gs,root,rows,cls)
            pos=r['root']
            hs={k:base.replay(data[k][1:len(h)+1],pos,rows,cls) for k,h in heads.items()}
            for k,h in heads.items():
                assert [cls[x] for x in h]==[cls[x] for x in hs[k]]
                assert base.encrypt(hs[k],pos,rows,cls)==data[k][1:1+len(h)]
            assert hs['W1'][29:56]==hs['E2'][34:61]
            assert base.encrypt(base.replay(s,pos,rows,cls),pos,rows,cls)==s[:r['width']]
            r['outside']={k:len(base.replay(v[1:],pos,rows,cls)) for k,v in data.items() if k not in heads}
            out[name+'_'+kind]=r
            print(name,kind,len(s),r['width'],r['pack_calls'],r['pack_caps'],flush=True)
    files=[base.SRC,base.SYNC,base.H5,alt,Path(__file__),Path(base.__file__),Path(tied.__file__),base.HERE/'pair_seed_calendar.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,scope='Raw1 starts, full W2 after header. N1394 or N2045 fixed training class words; H5 tied; outside lengths descriptive; all exposed. Beam16, packing cap1000.',hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
if __name__=='__main__':main()
