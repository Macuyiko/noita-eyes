from flip_audit import *
from collections import defaultdict
p=Path(__file__)
def compatible(e,cuts):
    masks=defaultdict(set)
    for (a,i),(b,j) in e.values():
        masks[a,i].add((a,i,b,j))
        masks[b,j].add((a,i,b,j))
    opts=[]
    for a,i in cuts:
        lo=max([j for k,j in segments(e) if k==a and j<i]+[0])
        opts.append([(a,t) for t in range(lo,i)])
    return any(x<y and masks[x]==masks[y] for x,y in product(*opts))
e=w|{('H3',28):o['H3',28]}
doc=json.loads(p.with_name('flip_audit.json').read_bytes())
res={s:[c for c in cs if compatible(e,c)] for s,cs in doc['free_signs'].items()}
print([(k,len(v),v[:3]) for k,v in res.items()],flush=True)
triples=[]
for cuts in combinations_with_replacement(segments(e),3):
    signs=[(-1)**sum(x==a for x,t in cuts[:i+1]) for i,(a,u) in enumerate(cuts)]
    if ok(data,e,cuts,signs):triples.append(cuts)
print(len(triples),triples[:4],flush=True)
p.with_suffix('.json').write_text(json.dumps(dict(signs=res,triples=triples,coordinates=doc['coordinates'],hashes=doc['hashes']|{p.name:sha256(p.read_bytes()).hexdigest(),'flip_audit.json':sha256(p.with_name('flip_audit.json').read_bytes()).hexdigest()}),indent=1))
