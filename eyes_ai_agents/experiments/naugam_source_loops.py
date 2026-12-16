"""Rate sieving by modular interval sums along a spanning forest of letter pairs."""
import hashlib
import json
import random
import re
from pathlib import Path

import numpy as np
from numba import njit
from naugam_blind_source_bits import corpus, encrypt, returns, source


def build_table():
    # table[g,l,w] allows rates with 0 in g*r + [l,l+w] modulo 83.
    table = np.zeros((83, 83, 83, 2), dtype=np.uint64)
    for r in range(1, 83):
        gap = np.arange(83)[:, None]
        low = np.arange(83)[None, :]
        first = (-gap*r-low) % 83
        flag = np.uint64(1 << ((r-1) % 64))
        table[:, :, :, (r-1)//64] |= (first[:, :, None] <= np.arange(83)).astype(np.uint64)*flag
    return table


@njit
def sieve(text, edges, offsets, table):
    results = np.empty((len(offsets), 2), dtype=np.uint64)
    # For each tree path store coefficient of rate and two interval endpoints.
    path = np.zeros((26, 26, 3), dtype=np.int64)
    for k, start in enumerate(offsets):
        component = np.arange(26)
        mask0 = np.uint64(0xffffffffffffffff)
        mask1 = np.uint64((1 << 18)-1)
        for i,j in edges:
            gap = j-i
            a,b = text[start+i],text[start+j]
            ca,cb = component[a],component[b]
            if ca == cb:
                # Direct return demands gap*r + [2-gap,1]; subtract tree path.
                coef = (gap-path[a,b,0]) % 83
                low = 2-gap-path[a,b,2]
                width = 1-path[a,b,1]-low
                if width < 82:
                    mask0 &= table[coef,low%83,width,0]
                    mask1 &= table[coef,low%83,width,1]
                if (mask0 | mask1) == 0:
                    break
            else:
                for x in range(26):
                    if component[x] != ca:
                        continue
                    for y in range(26):
                        if component[y] != cb:
                            continue
                        coef = path[x,a,0]+gap+path[b,y,0]
                        low = path[x,a,1]+2-gap+path[b,y,1]
                        high = path[x,a,2]+1+path[b,y,2]
                        path[x,y,0],path[x,y,1],path[x,y,2] = coef,low,high
                        path[y,x,0],path[y,x,1],path[y,x,2] = -coef,-high,-low
                for y in range(26):
                    if component[y] == cb:
                        component[y] = ca
        results[k,0],results[k,1] = mask0,mask1
    return results


def scan(text, ct, offsets, table):
    edges = np.array(sorted(returns(ct), key=lambda e:e[1]-e[0]), dtype=np.int64).reshape(-1,2)
    return sieve(text, edges, offsets, table)


if __name__ == '__main__':
    prose = re.sub('[^a-z]', '', source.read_bytes().decode('utf-8-sig').lower()).encode()
    text = np.frombuffer(prose, dtype=np.uint8)-97
    offsets = np.arange(len(text)-135)
    table = build_table()
    rng = random.Random(1951001)
    report = []
    for d,s in [(33,8),(30,11),(19,21),(13,31)]:
        start = rng.randrange(len(offsets))
        ct,key = encrypt(prose[start:start+136], d,s,rng)
        rate = s*pow(d,-1,83)%83
        row = dict(start=start, rate=rate,key_hash=hashlib.sha256(json.dumps(key).encode()).hexdigest())
        for label, sequence in [('fit',ct[:120]),('control',ct[60:120]+ct[:60])]:
            mask = scan(text,sequence,offsets,table)
            survivors = np.flatnonzero(mask.any(axis=1))
            row[label] = len(survivors)
            if label == 'fit':
                assert int(mask[start,(rate-1)//64]) >> ((rate-1)%64) & 1
                extended = scan(text,ct,survivors,table) & mask[survivors]
                assert int(extended[np.searchsorted(survivors,start),(rate-1)//64]) >> ((rate-1)%64) & 1
                row['extended'] = int(extended.any(axis=1).sum())
        report.append(row)
        print(row,flush=True)
    gate = all(r['fit']==1 for r in report)
    target = {}
    if gate:
        for name,row in json.loads(corpus.read_bytes())['full'].items():
            if len(row)>=120:
                target[name] = int(scan(text,row[:120],offsets,table).any(axis=1).sum())
    paths = (source,corpus,Path(__file__),Path(__file__).with_name('naugam_blind_source_bits.py'))
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(
        book_starts=len(offsets), plants=report,gate=gate,target=target,
        split='120 fit plus 16 continuation; target raw[0,120) if gated',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2))
