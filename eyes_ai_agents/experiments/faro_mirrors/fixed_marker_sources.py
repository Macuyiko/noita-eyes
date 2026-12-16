"""Exhaust one fixed eye/character correspondence with independent source offsets."""
from hashlib import sha256
import json
from pathlib import Path
import random

here = Path(__file__).parent
source = here.parents[1]/'data/corpus.json'
sources = [here.parent/'english_grimm_source/en_space.txt',
           here.parent/'lumikki_rank_source/fi_space.normalized.txt']


def masks(row,c):
    return bytes(x==c for x in row)


def longest_gap(row,c):
    points = [-1]+[i for i,x in enumerate(row) if x==c]+[len(row)]
    return max(b-a-1 for a,b in zip(points,points[1:]))


def scan(rows,text):
    # One byte per normalized Unicode character.
    symbols = {ch:i for i,ch in enumerate(sorted(set(text)))}
    encoded = bytes(map(symbols.__getitem__,text))
    incoming = [(masks(r,c),p,c) for p,r in enumerate(rows) for c in range(83)]
    patterns = {(p,c):pat for pat,p,c in incoming}
    results = []
    rng = random.Random(1940)
    planted = [rng.randrange(len(text)-len(r)+1) for r in rows]
    for ch,k in symbols.items():
        bitmap = bytes(int(i==k) for i in range(256))
        bank = encoded.translate(bitmap)
        for r,start in zip(rows,planted):
            probe = bytes(v==ch for v in text[start:start+len(r)])
            assert bank.find(probe)>=0 and bank[start:start+len(r)]==probe
        for c in range(83):
            hits = {}
            for p in sorted(range(8),key=lambda p:-patterns[p,c].count(1)):
                offset = bank.find(patterns[p,c])
                if offset<0:
                    break
                hits[p] = offset
            else:
                hits[8] = bank.find(patterns[8,c])
                for p,offset in hits.items():
                    if offset>=0:
                        assert masks(rows[p],c)==bytes(v==ch for v in text[offset:offset+len(rows[p])])
                results.append(dict(eye=c,letter=ch,offsets=[hits[p] for p in range(9)]))
    return results


if __name__ == '__main__':
    panels = json.loads(source.read_bytes())['full']
    outcomes = {}
    gaps = {}
    for start in (0,1):
        rows = [r[start:] for r in panels.values()]
        by_eye = {c:[longest_gap(r,c) for r in rows] for c in range(83)}
        best = min(map(max,by_eye.values()))
        gaps[start] = dict(minimax=best,winners={c:v for c,v in by_eye.items() if max(v)==best},
                           maximum_frequency=max(sum(r.count(c) for r in rows) for c in range(83)))
        for path in sources:
            text = path.read_text(encoding='utf8')
            for direction,data in [('forward',rows),('reverse',[r[::-1] for r in rows])]:
                fits = scan(data,text)
                k = f'{start}/{path.stem}/{direction}'
                outcomes[k] = fits
                print(k,len(fits),sum(v['offsets'][-1]>=0 for v in fits),flush=True)
    print(gaps)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=outcomes,gaps=gaps,
        coordinates='all nine raw0:end or raw1:end; first 8 fit; E5 evaluated retrospectively',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in [source,*sources,Path(__file__)]})))
