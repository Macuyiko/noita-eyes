"""A reversible period that visits all six states returns the first triple two periods later."""
import hashlib,itertools,json
from collections import Counter
from pathlib import Path
here=Path(__file__).resolve().parent
src=here.parent/'data/corpus.json'
full=json.loads(src.read_bytes())['full']
tracks=[full[n][s:s+30] for n,s in [('E4',68),('E5',69),('W4',71)]]
def audit(tracks,j,p):
    blocks=[tuple(t[a:a+p]) for a in (j,j+p) for t in tracks]
    first=sorted(t[j] for t in tracks)
    last=sorted(t[j+2*p] for t in tracks)
    return len(set(blocks))==6 and first!=last
def permutation_fit(tracks,j,p):
    # Fix the three distinguishable start states by renaming. Phase-specific
    # charts are pulled back to phase zero via invertibility of the prefix.
    for perm in itertools.permutations(range(6)):
        emit={}
        for a,t in enumerate(tracks):
            s=a
            for h in range(2*p+1):
                c=t[j+h]
                if emit.setdefault((s,h%p),c)!=c:break
                if h%p==p-1:s=perm[s]
            else:continue
            break
        else:return True
    return False
assert all(len({t[j] for t in tracks})==3 for j in range(30))
# Planted reversible period with distinguishable starts and all six states used.
for p in range(1,15):
    plant=[[6*(h%p)+(a+3*(h//p))%6 for h in range(2*p+1)] for a in range(3)]
    assert not audit(plant,0,p) and permutation_fit(plant,0,p)
result={}
for p in range(1,15):
    checked=[]
    for j in range(30-2*p):
        direct=audit(tracks,j,p)
        possible=permutation_fit(tracks,j,p)
        assert not (direct and possible)
        checked.append(dict(offset=j,counting_contradiction=direct,chart_possible=possible))
    result[p]=checked
print([(p,len(ls),sum(r['counting_contradiction'] for r in ls),[r['offset'] for r in ls if r['chart_possible']]) for p,ls in result.items()])
(here/'triple_period_return.json').write_text(json.dumps(dict(results=result,coordinates='full raw0 E4 68, E5 69, W4 71; offsets within length30 overlap',
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__))})))
