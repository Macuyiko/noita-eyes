"""Extend the frozen four-opening deck with arbitrary guarded new read heads."""
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).parent


def frontier(witness,panels,cap=100000):
    a,b,c,d=witness['rows']
    maps=[(a,b),(c,d)]
    slots={label:i for i,label in enumerate(witness['deck'])}
    fixed={int(k):v for k,v in witness['classes'].items()}
    guard={(maps[g][0]*h+maps[g][1])%83 for h,g in fixed.items()}
    active=[(fixed,guard,[(1,0)]*len(panels))]
    for raw in range(1,max(map(len,panels))):
        for j,p in enumerate(panels):
            if raw>=len(p):continue
            new=[]
            for heads,blocked,states in active:
                m,k=states[j]
                h=(m*slots[p[raw]]+k)%83
                if h in blocked:continue
                for g in ((heads[h],) if h in heads else (0,1)):
                    x,y=maps[g]
                    target=(x*h+y)%83
                    if target in heads or target==h:continue
                    s=states.copy()
                    s[j]=(x*m%83,(x*k+y)%83)
                    new.append((heads if h in heads else heads|{h:g},blocked|{target},s))
            if not new:return dict(firstImpossibleRaw=raw,panelIndex=j)
            if len(new)>cap:return dict(unknownAtRaw=raw)
            active=new
    return dict(complete=True)


def main():
    src=HERE/'affine_stutter_rejoin.json'
    corpus=HERE.parent/'data/corpus.json'
    rows=json.loads(corpus.read_bytes())['full']
    witness=json.loads(src.read_bytes())['guarded']['openingFork']['witness']
    assert witness
    # Hide every learned class. A generated short trace still has a legal extension.
    p='E1'
    small=witness|{'classes':{}}
    assert frontier(small,[rows[p][:12]])==dict(complete=True)
    individual={p:frontier(witness,[seq]) for p,seq in rows.items()}
    together=frontier(witness,list(rows.values()))
    out=dict(individual=individual,all=together,panelOrder=list(rows),scope='raw1 common start, deck and two moves frozen, guarded head set can grow without a numerical cap',
             hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [src,corpus,Path(__file__)]})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
    print(individual,together)


if __name__=='__main__':main()
