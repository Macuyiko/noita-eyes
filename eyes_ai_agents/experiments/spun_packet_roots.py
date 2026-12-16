"""Root domains for class-selected packet moves followed by a read-bank spin."""
from collections import Counter
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import random

from packet_class_returns import ROOT, direct, physical_rows
from private_clock_two_blocks import matching


def spin(rows,s):
    return [[20*(dst//20)+(dst%20+s)%20 if dst<60 else dst for dst in row] for row in rows]


def domains(rows,data,start):
    full=(1<<83)-1
    # Precompute inverse images for each possible byte of a destination mask.
    tables=[]
    for emitted in (False,True):
        table=[[0]*256 for _ in range(11)]
        for src in range(83):
            for j,row in enumerate(rows):
                if emitted and src//20!=j:
                    continue
                dst=row[src]
                table[dst//8][1<<(dst%8)] |= 1<<src
        for block in table:
            for b in range(1,256):
                block[b] |= block[b&(b-1)]|block[b&-b]
        tables.append(table)
    @lru_cache(maxsize=16384)
    def back(good,emitted):
        if good==full and not emitted:
            return full
        mask=0
        for block,b in zip(tables[emitted],good.to_bytes(11,'little')):
            mask |= block[b]
        return mask
    out={}
    for x in range(83):
        allowed=full
        for panel in data.values():
            good=full
            for c in reversed(panel[start:]):
                good=back(good,c==x)
            allowed &= good
        out[x]=allowed
    return out


def orbit(rows):
    # Ordered pair of distinct slot positions under all compositions.
    seen={(0,1)}
    queue=[(0,1)]
    for a,b in queue:
        for row in rows:
            ab=(row[a],row[b])
            if ab not in seen:
                seen.add(ab)
                queue.append(ab)
    return len(seen)


def run():
    raw=(ROOT/'data/corpus.json').read_bytes()
    data=json.loads(raw)['full']
    source=Path(__file__).with_name('packet_class_returns.json')
    big,small=json.loads(source.read_bytes())['selected_rules']
    base=physical_rows(big,small)
    rows=spin(base,1)
    rng=random.Random(1838)
    root=rng.sample(range(83),83)
    plant={}
    for p,r in data.items():
        deck=root.copy()
        ct=[]
        for _ in r:
            x=rng.randrange(60)
            ct.append(deck[x])
            nxt=[None]*83
            for t,dst in enumerate(rows[x//20]):
                nxt[dst]=deck[t]
            deck=nxt
        plant[p]=ct
    positive=domains(rows,plant,0)
    assert all(positive[x] & (1<<root.index(x)) for x in range(83))
    assert not domains(rows,{'bad':[7,7]},0)[7]
    tests={}
    for start in (0,1):
        dom=domains(rows,data,start)
        tests[start]=dict(hist=Counter(m.bit_count() for m in dom.values()),
                          possible=matching(dom,83) is not None,
                          masks=[str(dom[x]) for x in range(83)])
    expected=[direct(rows,lag)*sum(len(p)-1-lag for p in data.values())/(1200*10**lag)
              for lag in range(1,6)]
    return dict(corpus_sha256=sha256(raw).hexdigest(),
                code_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                source_sha256=sha256(source.read_bytes()).hexdigest(),
                rows_sha256=sha256(bytes(x for r in rows for x in r)).hexdigest(),
                plant_root_sha256=sha256(bytes(root)).hexdigest(),tests=tests,
                pair_orbit_before=orbit(base),pair_orbit_after=orbit(rows),
                expected_body_lags_1_to_5=expected)


if __name__=='__main__':
    print(json.dumps(run(),indent=2))
