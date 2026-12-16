"""Locate a single insertion using two partial bijections, then one affine master wheel."""
import json
from collections import Counter
from hashlib import sha256
from pathlib import Path
import numpy as np
from affine_master_one_west_break import equations, basis


def aligned(e, w, gap):
    assert len(w) == len(e) + 1 and 0 <= gap < len(w)
    return [(w[i+int(i>=gap)],c,int(i>=gap)) for i,c in enumerate(e)]


def separate_bijections(pairs):
    for side in (0,1):
        segment = [(w,e) for w,e,s in pairs if side == s]
        if len(set(segment)) != len(set(w for w,e in segment)):
            return False
        if len(set(segment)) != len(set(e for w,e in segment)):
            return False
    return True


def forced_collision(b):
    seen = {}
    for c,row in enumerate(b[:83]):
        key = row.tobytes()
        if key in seen:
            return [seen[key],c]
        seen[key] = c
    return None


def gate():
    rng = np.random.default_rng(2032)
    for gap in range(67):
        master = rng.permutation(83)
        coords = np.argsort(master)
        stride = int(rng.integers(1,83))
        west_offset = 7
        shift = rng.integers(83,size=83)
        h = rng.integers(83,size=66).tolist()
        extra = int(rng.integers(83))
        wh = h[:gap]+[extra]+h[gap:]
        def emit(heads,a,phase):
            out = []
            for v in heads:
                out.append(master[(v-phase)*pow(a,-1,83)%83])
                phase = (phase+shift[v])%83
            return out
        pairs = aligned(emit(h,1,0),emit(wh,stride,west_offset),gap)
        assert separate_bijections(pairs)
        m = equations(pairs,[],len(pairs),stride,83)
        assert not (m @ np.r_[coords,west_offset,shift[extra],0] % 83).any()
        assert forced_collision(basis(m,83)) is None


def main():
    gate()
    src = Path('data/corpus.json')
    p = json.loads(src.read_bytes())['full']
    e,w,t = p['E5'][33:99],p['W4'][34:101],p['E2']
    freq = Counter(t[39:71])
    ties = [(t[i+35],t[i],t[i+36],t[i+1]) for i in range(39,70)
            if min(freq[t[i]],freq[t[i+1]])>1]
    result = {}
    for gap in range(67):
        pairs = aligned(e,w,gap)
        if not separate_bijections(pairs):
            continue
        west,combined = [],[]
        for stride in range(1,83):
            for extra,target in [( [],west),(ties,combined)]:
                if target is combined and stride not in west:
                    continue
                m = equations(pairs,extra,len(pairs),stride,83)
                if forced_collision(basis(m,83)) is None:
                    target.append(stride)
        result[gap+34] = dict(west=west,combined=combined)
    files = [src,Path(__file__),Path(__file__).with_name('affine_master_one_west_break.py')]
    report = dict(gaps=result,plants=67,seed=2032,
                  coordinates='All raw0 W4[34:101) vs E5[33:99), weak E2[39:71) lag35. All exposed. Only necessary conditions tested.',
                  hashes={str(f):sha256(f.read_bytes()).hexdigest() for f in files})
    Path(__file__).with_suffix('.json').write_text(json.dumps(report,indent=1))
    print(result)


if __name__ == '__main__':
    main()
