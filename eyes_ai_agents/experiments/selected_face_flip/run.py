import itertools
import json
import random
from collections import Counter
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def graph(rows,start):
    rejected=[];allowed=[]
    for a,b in itertools.combinations(range(83),2):
        witness=None
        for p,row in rows.items():
            projected=[(i,x) for i,x in enumerate(row) if i>=start and x in (a,b)]
            for (i,x),(j,y) in zip(projected,projected[1:]):
                if x==y:
                    witness=dict(panel=p,start=i,end=j+1,repeated=x,absent=b if x==a else a)
                    break
            if witness is not None:
                break
        if witness is None:
            allowed.append((a,b))
        else:
            rejected.append(dict(pair=(a,b),witness=witness))
    neighbors={a:[] for a in range(83)}
    for a,b in allowed:
        neighbors[a].append(b);neighbors[b].append(a)
    isolated=[a for a in range(83) if not neighbors[a]]
    return dict(start=start,allowed=allowed,rejected=rejected,isolated=isolated,
                degree_histogram=sorted(Counter(map(len,neighbors.values())).items()),
                maximum_paired_cards_upper=(83-len(isolated))//2)

def plant(seed,shape):
    rng=random.Random(seed)
    labels=list(range(83));rng.shuffle(labels)
    faces=[labels[i:i+2] for i in range(0,82,2)];aux=labels[82]
    initial=list(range(41));rng.shuffle(initial)
    orientation=[rng.randrange(2) for _ in range(41)]
    rows={};inputs={}
    for p,model in shape.items():
        deck=initial[:];front=orientation[:]
        marker=rng.randrange(len(model))
        row=[];plain=[]
        for t in range(len(model)):
            if t==marker:
                row.append(aux);plain.append(41)
            else:
                rank=rng.randrange(41);card=deck[rank]
                row.append(faces[card][front[card]]);plain.append(rank)
                front[card]^=1;deck.pop(rank);deck.insert(0,card)
        rows[p]=row;inputs[p]=plain
    fits=[]
    for start in (0,1,2):
        fit=graph(rows,start)
        allowed={tuple(p) for p in fit['allowed']}
        assert all(tuple(sorted(pair)) in allowed for pair in faces)
        assert len(fit['isolated'])<=1
        fits.append(dict(start=start,allowed_count=len(allowed),isolated=fit['isolated']))
    return dict(seed=seed,faces=faces,auxiliary=aux,initial=initial,orientation=orientation,
                rows=rows,inputs=inputs,fits=fits)

def main():
    source=ROOT/'data/corpus.json'
    rows=json.loads(source.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    # Exhaustive binary alternation oracle before target scans.
    binary=0
    for n in range(11):
        for word in itertools.product((0,1),repeat=n):
            expected=all(a!=b for a,b in zip(word,word[1:]))
            alternating=all(word[j]==word[0]^(j%2) for j in range(n)) if n else True
            assert expected==alternating
            binary+=1
    plants=[plant(618000+i,rows) for i in range(6)]
    fits=[graph(rows,start) for start in (0,1,2)]
    perm=list(range(83));random.Random(618999).shuffle(perm)
    renamed={p:[perm[x] for x in row] for p,row in rows.items()}
    controls=[graph(renamed,start) for start in (0,1,2)]
    for fit,control in zip(fits,controls,strict=True):
        assert {tuple(sorted((perm[a],perm[b]))) for a,b in fit['allowed']}==set(map(tuple,control['allowed']))
        assert sorted(perm[a] for a in fit['isolated'])==control['isolated']
        print('start',fit['start'],'allowed',len(fit['allowed']),'isolated',len(fit['isolated']),
              'paired-card upper',fit['maximum_paired_cards_upper'],flush=True)
    output=dict(hashes={str(p.relative_to(ROOT)):digest(p) for p in (source,HERE/'PLAN.md',Path(__file__))},
                binary_cases=binary,plants=plants,results=fits,control_permutation=perm,controls=controls)
    (HERE/'result.json').write_text(json.dumps(output,indent=2)+'\n')

if __name__=='__main__':
    main()
