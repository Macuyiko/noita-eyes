"""Recheck loop survivors with all return intervals anchored at each letter."""
import hashlib
import json
import random
import re
from pathlib import Path

import numpy as np
from naugam_source_loops import build_table, corpus, encrypt, returns, scan, source

all_slots = (1 << 83)-1


def rotate(bits, n):
    n %= 83
    return ((bits << n) | (bits >> (83-n))) & all_slots


def spread(bits, low, width):
    if width >= 82:
        return all_slots if bits else 0
    size = 1
    while size <= width:
        step = min(size, width+1-size)
        bits |= rotate(bits, step)
        size += step
    return rotate(bits, low)


def consistent(word, edges, rate):
    pairs = [(word[i],word[j],(j-i)*rate+2-(j-i),j-i-1) for i,j in edges]
    for root in dict.fromkeys(word):
        domains = {ch:all_slots-1 for ch in word}
        domains[root] = 1
        changed = True
        while changed:
            changed = False
            for a,b,lo,width in pairs:
                for x,y,left in ((a,b,lo),(b,a,-lo-width)):
                    new = domains[y] & spread(domains[x],left,width)
                    if not new:
                        return False
                    if new != domains[y]:
                        domains[y] = new
                        changed = True
    return True


def retrieve(ct):
    masks = scan(text,ct,offsets,table)
    edges = sorted(returns(ct),key=lambda p:p[1]-p[0])
    hits = []
    for i in np.flatnonzero(masks.any(axis=1)):
        bits = int(masks[i,0]) | (int(masks[i,1]) << 64)
        while bits:
            bit = bits & -bits
            rate = bit.bit_length()
            if consistent(prose[i:i+120],edges,rate):
                hits.append((int(i),rate))
            bits ^= bit
    return hits


if __name__ == '__main__':
    prose = re.sub('[^a-z]', '', source.read_bytes().decode('utf-8-sig').lower()).encode()
    text = np.frombuffer(prose,dtype=np.uint8)-97
    offsets = np.arange(len(text)-135)
    table = build_table()
    rng = random.Random(1953001)
    plants = []
    for d,s in [(33,8),(30,11),(19,21),(13,31)]:
        i = rng.randrange(len(offsets))
        ct,key = encrypt(prose[i:i+136],d,s,rng)
        rate = s*pow(d,-1,83)%83
        hits = retrieve(ct[:120])
        control = retrieve(ct[60:120]+ct[:60])
        assert (i,rate) in hits
        extension = [(j,r) for j,r in hits if consistent(prose[j:j+136],list(returns(ct)),r)]
        assert (i,rate) in extension
        plants.append(dict(start=i,rate=rate,hits=hits,control=control,extension=extension,
                           key_hash=hashlib.sha256(json.dumps(key).encode()).hexdigest()))
        print(i,len(hits),len(control),len(extension),flush=True)
    gate = all(len({j for j,r in p['hits']})==1 for p in plants)
    target = {}
    if gate:
        for name,row in json.loads(corpus.read_bytes())['full'].items():
            if len(row) >= 137:
                hits = retrieve(row[1:121])
                target[name] = dict(hits=hits,control=retrieve(row[61:121]+row[1:61]),
                    extension=[(j,r) for j,r in hits if consistent(prose[j:j+136],list(returns(row[1:137])),r)])
    paths = (source,corpus,Path(__file__),Path(__file__).with_name('naugam_source_loops.py'),Path(__file__).with_name('naugam_blind_source_bits.py'))
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(gate=gate,plants=plants,target=target,
        split='120 fit and 16 continuation, target raw[1,121) / [121,137) where long enough, previously exposed',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2))
