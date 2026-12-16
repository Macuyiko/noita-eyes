"""Three-step count certificate independent of how many other trigger reads occur."""
from pathlib import Path
import hashlib
import itertools
import json
from anonymous_guarded_overlap import make,fold
from overlap_hidden_orbits import test
HERE=Path(__file__).resolve().parent

def check():
    source=HERE.parent/'data/corpus.json'
    data=json.loads(source.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    rows=[data[n][a:b] for n,a,b in [('E4',57,102),('W4',59,105),('E5',58,103)]]
    assert rows[0][10]==rows[0][33]==rows[0][37] and rows[1][8]==rows[1][34]
    # The translation difference after the two raw67 trigger reads and up to
    # the equal raw90/93 read consists of West template updates 8,9,10.
    # Column 10 is ordinary on West. From the East raw90 read to raw94
    # the last three updates are at template columns 34,35,36.
    # Equal counts there give an identity on the trigger orbit and hence
    # put the card back in its just-left reserve slot.
    result=[]
    for later in (39,41):
        args=make(rows,[(10,0),(later,2)],True)
        cols=sorted(set(range(45))-{10,later})
        for budget in (0,1,2,3):
            counts=dict(total=0,countRule=0,closure=0,abelian=0)
            survivors=[]
            for subset in itertools.combinations(cols,budget):
                counts['total']+=1
                chosen=set(subset)
                if len(chosen&{8,9})==len(chosen&{34,35,36}):continue
                counts['countRule']+=1
                raw,start,end,groups,tokens=args
                g=groups.copy();keys=tokens.copy()
                for j in subset:
                    m=tokens==j
                    g[m]=1;keys[m]=46
                if not fold(raw,start,end,g,keys,True):continue
                counts['closure']+=1
                if test((raw,start,end,g,keys)) is not None:continue
                counts['abelian']+=1
                survivors.append(subset)
            print(later,budget,counts,flush=True)
            result.append(dict(later=later,budget=budget,counts=counts,survivors=survivors))
    files=(source,Path(__file__),HERE/'overlap_hidden_orbits.py',HERE/'anonymous_guarded_overlap.py')
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=result,raw={'WestBefore':[68,69,70],'EastAfter':[91,92,93]},hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':check()
