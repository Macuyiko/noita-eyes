"""Literal-transcript and degenerate-move extensions of the N1496 source scan."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import hashlib
import json
import random
import numpy as np
from naugam_transcribing_scan import QUOTE,LETTERS,WIDTH
from naugam_blind_crib_capacity import filter_rates,intervals,ROOT
from hermetic_naugam_returns import pure,screen

HERE=Path(__file__).resolve().parent
PROFILES={'letters':LETTERS,'literal':list(QUOTE.replace('\n',' '))}


def prepare(text):
    windows=[]
    for i in range(len(text)-WIDTH+1):
        lookup={}
        t=[lookup.setdefault(c,len(lookup)) for c in text[i:i+WIDTH]]
        assert max(t)<26
        windows.append((t,np.array(t)))
    return windows


def evaluate(job):
    name,row,profile,kinds=job
    pts=prepare(PROFILES[profile])
    survivors=[]
    for j in range(len(row)-WIDTH+1):
        ct=row[j:j+WIDTH];edges=intervals(ct)
        for i,(pt,array) in enumerate(pts):
            if 'positive' in kinds:
                for x in np.flatnonzero(filter_rates(array,edges)[:,1]):
                    r=int(x)+1
                    if screen(pt,ct,r):survivors.append((i,j,r))
            if 'zero' in kinds:
                if pure(pt,ct):survivors.append((i,j,'pure'))
                if screen(pt,ct,0):survivors.append((i,j,0))
    return dict(name=name,profile=profile,placements=len(pts)*(len(row)-WIDTH+1),after=survivors)


def main():
    source=ROOT/'data/corpus.json'
    rows=json.loads(source.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    rng=random.Random(1496002)
    controls=[]
    for d,s in [(7,0),(0,31),(0,0),(33,8)]:
        text=PROFILES['literal'][20:116]
        root=rng.sample(range(83),83)
        alphabet=sorted(set(text))
        heads=dict(zip(alphabet,rng.sample(range(37),len(alphabet))))
        ct=[];deck=root.copy()
        for c in text:
            h=heads[c];ct.append(deck[h])
            j=(h+d)%83;deck[h],deck[j]=deck[j],deck[h]
            if s:deck=deck[-s:]+deck[:-s]
        want='pure' if not d else s*pow(d,-1,83)%83
        report=evaluate(('control',ct,'literal',['positive','zero']))
        assert (20,0,want) in report['after']
        controls.append(dict(d=d,s=s,expected=want,after=report['after'],keyHash=hashlib.sha256(json.dumps([root,heads],sort_keys=True).encode()).hexdigest()))
    jobs=[(n+suffix,r if not suffix else r[len(r)//2:]+r[:len(r)//2],profile,kinds)
          for n,r in rows.items() for suffix in ('','_rotate')
          for profile,kinds in [('letters',['zero']),('literal',['positive','zero'])]]
    with ProcessPoolExecutor(max_workers=8) as pool:
        results=list(pool.map(evaluate,jobs))
    print('survivors',[(r['name'],r['profile'],len(r['after'])) for r in results if r['after']],flush=True)
    files=(source,Path(__file__),HERE/'naugam_transcribing_scan.py',HERE/'naugam_transcribing_scan.json',HERE/'naugam_blind_crib_capacity.py',HERE/'hermetic_naugam_returns.py')
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(profile='literal case and punctuation as supplied, replace each newline with one space; retain double space',controls=controls,results=results,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':main()
