"""Join exact source-space placements across panels with a common unknown eye partition."""
from hashlib import sha256
import json
from pathlib import Path
import random
from pysat.solvers import Cadical195
from fixed_marker_sources import sources,source


def placements(row,text,space_bits):
    # Bit j represents source start j; equal eye labels require equal space flags.
    starts = (1<<(len(text)-len(row)+1))-1
    first = {}
    for i,c in enumerate(row):
        if c in first:
            starts &= ~((space_bits>>first[c])^(space_bits>>i))
        else:
            first[c] = i
    offsets = {}
    count = starts.bit_count()
    pattern = starts.to_bytes((len(text)+7)//8,'little')
    for byte_idx,byte in enumerate(pattern):
        while byte:
            bit = byte & -byte
            byte ^= bit
            j = byte_idx*8+bit.bit_length()-1
            required = sum(1<<c for c,i in first.items() if text[j+i]==' ')
            offsets.setdefault(required,j)
    return count,first,offsets


def solve(options,indices):
    top = 83
    clauses = []
    for p in indices:
        _,first,offsets = options[p]
        choices = []
        for required in offsets:
            top += 1
            choices.append(top)
            clauses.extend([-top,c+1 if required>>c&1 else -1-c] for c in first)
        clauses.append(choices)
    with Cadical195(bootstrap_with=clauses) as sat:
        if not sat.solve():
            return None
        m = set(sat.get_model())
        group = [c for c in range(83) if c+1 in m]
        return group


def scan(rows,text):
    packed = bytearray((len(text)+7)//8)
    for i,ch in enumerate(text):
        if ch==' ':
            packed[i//8] |= 1<<(i%8)
    options = [placements(row,text,int.from_bytes(packed,'little')) for row in rows]
    all_fit = solve(options,range(9))
    out = dict(local=[count for count,_,_ in options],distinct=[len(z) for _,_,z in options],
               eight=solve(options,range(8)),all_nine=all_fit)
    if all_fit is not None:
        out['offsets'] = []
        for row,(_,first,offsets) in zip(rows,options):
            key = sum(1<<c for c in first if c in all_fit)
            j = offsets[key]
            assert [x in all_fit for x in row]==[x==' ' for x in text[j:j+len(row)]]
            out['offsets'].append(j)
    else:
        # Find a smallest impossible panel subset. Stop at first by size.
        from itertools import combinations
        out['minimal'] = next(list(sub) for size in range(1,10) for sub in combinations(range(9),size)
                              if solve(options,sub) is None)
    return out


if __name__ == '__main__':
    panels = list(json.loads(source.read_bytes())['full'].values())
    rng = random.Random(1944)
    true = set(rng.sample(range(83),14))
    plant = 'xxxxx'.join(''.join(' ' if c in true else 'x' for c in row) for row in panels)
    assert scan(panels,plant)['all_nine'] is not None
    results = {}
    for start in (0,1):
        rows = [r[start:] for r in panels]
        for path in sources:
            text = path.read_text(encoding='utf8')
            for direction,data in [('forward',rows),('reverse',[r[::-1] for r in rows])]:
                result = scan(data,text)
                results[f'{start}/{path.stem}/{direction}'] = result
                print(start,path.stem,direction,result['local'],result.get('minimal'),flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,
        coordinates='all nine raw0:end or raw1:end; previously examined; offsets in normalized text',
        plant_sha256=sha256(plant.encode()).hexdigest(),
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,*sources,Path(__file__))})))
