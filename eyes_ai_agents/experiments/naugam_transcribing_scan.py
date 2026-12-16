"""Scan every relative placement of a user-supplied passage without presuming a panel start."""
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
from pathlib import Path
import random
import re
import numpy as np
from hermetic_naugam_returns import screen
from naugam_blind_crib_capacity import filter_rates,intervals,physical,ROOT

HERE=Path(__file__).resolve().parent
QUOTE="""While we're impressed, we must ask you this
is it really worth transcribing these? Do
you really expect us the reveal the real secret?
We can tell you this  it is possible but
even we don't know how."""
LETTERS=[ord(c)-97 for c in re.sub('[^a-z]','',QUOTE.lower())]
WIDTH=96


def scan(job):
    name,row=job
    nts=len(LETTERS)-WIDTH+1
    ct_starts=len(row)-WIDTH+1
    before=0
    survivors=[]
    for j in range(ct_starts):
        ct=row[j:j+WIDTH]
        edges=intervals(ct)
        # Reuse an exclusion from any already-examined exact overlap only if
        # its entire tested window is contained. All windows here have equal length.
        for i in range(nts):
            pt=LETTERS[i:i+WIDTH]
            flags=filter_rates(np.array(pt),edges)
            for x in np.flatnonzero(flags[:,1]):
                rate=int(x)+1;before+=1
                if screen(pt,ct,rate):survivors.append((i,j,rate))
    return dict(name=name,placements=nts*ct_starts,pairsBeforeClosure=before,after=survivors)


def main():
    source=ROOT/'data/corpus.json'
    rows=json.loads(source.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    rng=random.Random(1496)
    controls=[]
    for i,j,d,s in [(4,9,33,8),(25,1,19,21),(11,5,30,11)]:
        text=rng.choices(range(26),k=j)+LETTERS[i:i+99]+rng.choices(range(26),k=7)
        ct,key=physical(text,d,s,rng)
        controls.append((f'{i}-{j}',ct,i-j,s*pow(d,-1,83)%83,hashlib.sha256(json.dumps(key,sort_keys=True).encode()).hexdigest()))
    with ProcessPoolExecutor(max_workers=8) as pool:
        planted=list(pool.map(scan,[(n,row) for n,row,*_ in controls]))
        gate=True
        for report,(_,_,offset,rate,keyhash) in zip(planted,controls):
            same={(i-j,r) for i,j,r in report['after']}
            report.update(expected=[offset,rate],keyHash=keyhash)
            gate &= same=={(offset,rate)}
            print('plant',report['name'],len(report['after']),same,flush=True)
        results=[]
        if gate:
            work=list(rows.items())+[(n+'_rotate',r[len(r)//2:]+r[:len(r)//2]) for n,r in rows.items()]
            for result in pool.map(scan,work):
                results.append(result)
                print(result['name'],result['placements'],result['pairsBeforeClosure'],len(result['after']),flush=True)
    files=(source,Path(__file__),HERE/'naugam_blind_crib_capacity.py',HERE/'hermetic_naugam_returns.py')
    out=dict(quote=QUOTE,normalizedLength=len(LETTERS),width=WIDTH,planted=planted,gate=gate,results=results,coords='all raw0 inclusive start positions, raw [j,j+96), quote normalized [i,i+96)',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))

if __name__=='__main__':main()
