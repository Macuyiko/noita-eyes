import json
from hashlib import sha256
from pathlib import Path
from pair_header_prefix_geometry import cases,geometry,fits

src=Path('data/corpus.json')
short=Path(__file__).with_name('five_auxiliary_split.json')
bounds=Path(__file__).with_name('pair_header_prefix_geometry.json')
p=json.loads(src.read_bytes())['full']
sets=[s for family in json.loads(short.read_bytes())['rescues'].values() for s in family]
result={}
for pair,data in json.loads(bounds.read_bytes())['results'].items():
    a,b=pair.split('/')
    l,r=p[a],p[b]
    n=max(data['maxima'].values())
    retained=[]
    for aux in sets:
        for name,f,s in cases():
            if data['maxima'][name]!=n or (f is None)!=(l[0] in aux) or (s is None)!=(r[0] in aux):continue
            if fits(l[:n+1],r[:n+1],*geometry(f,s),aux):
                retained.append(aux)
                break
    result[pair]=retained
print([(k,len(v)) for k,v in result.items() if len(v)!=23])
common=set(map(tuple,sets)).intersection(*(set(map(tuple,v)) for v in result.values()))
print('joint necessary',len(common))
out=dict(results=result,common=sorted(common),scope='N2033 candidate sets with pointwise static auxiliaries. Separate local geometry at each N2034 maximum; speculative, all exposed.',
         hashes={str(f):sha256(f.read_bytes()).hexdigest() for f in (src,short,bounds,Path(__file__),Path(__file__).with_name('pair_header_prefix_geometry.py'))})
Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=1))
