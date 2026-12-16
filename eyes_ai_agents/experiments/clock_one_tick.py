import hashlib
import json
from pathlib import Path
from clock_one_break import allowed,domains,spectrum,refined

HERE=Path(__file__).resolve().parent


def scan(data,cases):
    answer=[]
    guarded=[]
    for name,boundary,_ in cases:
        panel=data[name]
        left=panel[1:boundary]
        right=panel[boundary:]
        parts=[p[1:] for n,p in data.items() if name!=n]+[left,right]
        base=domains(parts)
        cross=[(a,boundary+j-i) for i,a in enumerate(left,1)
               for j,b in enumerate(right) if a==b]
        for extra in (-2,-1,1,2):
            masks=base[:]
            for c,gap in cross:
                for k in range(2,84):
                    if (gap+extra-1)%k==0 or (gap+extra+1)%k==0:
                        masks[k]&=~(1<<c)
            m=allowed(masks)
            if spectrum(m):
                fit=refined(parts,m)
                if fit:
                    answer.append([name,boundary,extra,fit])
                    jump=1+extra
                    if jump==0:continue
                    strong=masks[:]
                    for i,c in enumerate(panel[1:],1):
                        for j in range(i+1,len(panel)):
                            if panel[j]!=c:continue
                            dt=j-i+(extra if i<boundary<=j else 0)
                            for k in range(2,84):
                                if (dt-jump)%k==0 or (dt+jump)%k==0:
                                    strong[k] &= ~(1<<c)
                    # A zero displacement mod k at the exceptional advance
                    # repeats the output for any readable label on that orbit.
                    for k in range(2,84):
                        if jump%k==0:
                            for c in set(panel[1:]):strong[k]&=~(1<<c)
                    gm=allowed(strong)
                    if spectrum(gm):
                        possible=refined(parts,gm)
                        if possible:guarded.append([name,boundary,extra,possible])
    return answer,guarded


def main():
    source=HERE.parent/'data/corpus.json'
    obj=json.loads(source.read_bytes())
    data=obj['full']
    prev=HERE/'clock_one_break.json'
    cases=json.loads(prev.read_bytes())['target']['refined_pass']
    dropped={}
    for name in data:
        rows=[p[1:] for n,p in data.items() if n!=name]
        assert len({c for row in rows for c in row})==83
        dropped[name]=refined(rows,allowed(domains(rows)))
    # Physical single-extra-tick fixture; all panels use a common fixed read set.
    import random
    rng=random.Random(1853)
    key=rng.sample(range(83),83)
    plant={}
    for name,row in data.items():
        phase=rng.randrange(83)
        plant[name]=[key[(3*rng.randrange(27)+phase+t+int(name=='E2' and t>=55))%83] for t in range(len(row))]
    pweak,pstrong=scan(plant,[['E2',55,None]])
    assert all(any(v[:3]==['E2',55,1] for v in result) for result in (pweak,pstrong))
    weak,strong=scan(data,cases)
    return dict(pass_cases=weak,guarded_pass=strong,tested=4*len(cases),omit_panel=dropped,
                seed=1853,key_sha256=hashlib.sha256(bytes(key)).hexdigest(),coords=obj['coordinates'],
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,prev,Path(__file__),HERE/'clock_one_break.py')})


if __name__=='__main__':
    print(json.dumps(main(),separators=(',',':')))
