"""Fit the two fixed plaintext heads of each of the 12 cycle triples jointly."""
from hashlib import sha256
from itertools import permutations,product
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from fixed_marker_sources import sources,source

here = Path(__file__).parent
prior = here/'one_double_components.json'
options = json.loads(prior.read_bytes())['cycle_options']
panels = list(json.loads(source.read_bytes())['full'].values())


def scan(path,start):
    text = path.read_text(encoding='utf8')
    chars = sorted(set(text))
    encoded = bytes(map({ch:i for i,ch in enumerate(chars)}.__getitem__,text))
    targets = []
    for cycle in product(*options[str(start)]):
        pats = []
        for panel in panels:
            p = bytes(1+(cycle.index(c)+t)%3 if c in cycle else 0 for t,c in enumerate(panel[start:]))
            assert 3 not in p
            pats.append(p)
        order = sorted(range(8),key=lambda j:pats[j].count(1)+pats[j].count(2),reverse=True)
        for rev in (False,True):
            targets.append((cycle,rev,[p[::-1] if rev else p for p in pats],order))
    results = []
    for a,b in permutations(range(len(chars)),2):
        trans = bytearray(256)
        trans[a],trans[b] = 1,2
        data = encoded.translate(trans)
        for cycle,rev,pats,order in targets:
            hits = [-1]*9
            for j in order:
                hits[j] = data.find(pats[j])
                if hits[j]<0:
                    break
            else:
                hits[8] = data.find(pats[8])
                for j,off in enumerate(hits):
                    if off>=0:
                        assert pats[j]==bytes(1 if ch==chars[a] else 2 if ch==chars[b] else 0
                                              for ch in text[off:off+len(pats[j])])
                results.append(dict(cycle=cycle,reverse=rev,letters=[chars[a],chars[b]],offsets=hits))
    return results


if __name__ == '__main__':
    control = {}
    with TemporaryDirectory() as folder:
        fake = Path(folder)/'control.txt'
        for start in (0,1):
            cyc = tuple(col[-1] for col in options[str(start)])
            blocks = []
            for row in panels:
                blocks.append(''.join('a' if c==cyc[-t%3] else 'b' if c==cyc[(1-t)%3] else 'x'
                                      for t,c in enumerate(row[start:])))
            fake.write_text('xxx'.join(blocks),encoding='utf8')
            fits = scan(fake,start)
            assert any(x['cycle']==cyc and not x['reverse'] and x['letters']==['a','b']
                       and min(x['offsets'])>=0 for x in fits)
            control[start] = sha256(fake.read_bytes()).hexdigest()
    result = {}
    for start in (0,1):
        for path in sources:
            hits = scan(path,start)
            result[f'{start}/{path.stem}'] = hits
            print(start,path.stem,[(sum(x['reverse']==rev for x in hits),
                  sum(x['reverse']==rev and x['offsets'][-1]>=0 for x in hits)) for rev in (False,True)],flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=result,plant_hashes=control,
        coordinates='raw0/1 complete panels; eight fit, E5 tested retrospectively; reverse reflects marker masks',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in [source,prior,*sources,Path(__file__)]})))
