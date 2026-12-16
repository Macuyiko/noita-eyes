"""Independent modular-residue check of the four guarded single-tick modifications."""
from hashlib import sha256
import json
from pathlib import Path
from clock_return_cover import eye_masks,cover

HERE=Path(__file__).resolve().parent


def main():
    source=HERE.parent/'data/corpus.json'
    data=json.loads(source.read_bytes())['full']
    result={}
    for name,p in data.items():
        fixed=eye_masks([row for n,row in data.items() if n!=name])
        times={c:[j for j in range(1,len(p)) if p[j]==c] for c in set(p[1:])}
        survivors=[]
        for t in range(2,len(p)):
            for extra in (-2,-1,1,2):
                m={}
                for k,mask in fixed.items():
                    for c,indices in times.items():
                        residues={(j+(extra if j>=t else 0))%k for j in indices}
                        if any((z+step)%k in residues for z in residues for step in (1,1+extra)):
                            mask &= ~(1<<c)
                    if mask.bit_count()>=k:m[k]=mask
                if cover(m,83):survivors.append([t,extra])
        result[name]=survivors
    return dict(cases=result,checked=sum((len(p)-2)*4 for p in data.values()),
                hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in
                        [source,Path(__file__),HERE/'clock_return_cover.py']})


if __name__=='__main__':
    print(json.dumps(main()))
