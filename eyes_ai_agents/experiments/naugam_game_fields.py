"""Blind joint rate retrieval across independent localization fields."""
import csv
import hashlib
import json
import random
import re
from pathlib import Path

import numpy as np
from naugam_source_loops import build_table, corpus, returns, scan
from naugam_source_propagation import consistent

here = Path(__file__).parent
source = here/'book_source/resources/common.csv'


def placements(fields, ct, table):
    size = len(ct)
    edges = sorted(returns(ct[:-16]), key=lambda edge: edge[1]-edge[0])
    hits = []
    for field, text in fields.items():
        if len(text) < size:
            continue
        starts = np.arange(len(text)-size+1)
        masks = scan(np.frombuffer(text, dtype=np.uint8)-97, ct[:-16], starts, table)
        for i in np.flatnonzero(masks.any(axis=1)):
            bits = int(masks[i,0]) | (int(masks[i,1]) << 64)
            while bits:
                bit = bits & -bits
                rate = bit.bit_length()
                if consistent(text[i:i+size-16], edges, rate):
                    hits.append((field, int(i), rate))
                bits ^= bit
    return hits


def run(fields, panels, table):
    fits = {name:placements(fields,row,table) for name,row in panels.items()}
    shared = set.intersection(*[{r for f,i,r in hits} for hits in fits.values()])
    extended = {}
    for name,row in panels.items():
        edges = list(returns(row))
        extended[name] = [(f,i,r) for f,i,r in fits[name] if r in shared and
                          consistent(fields[f][i:i+len(row)],edges,r)]
    return dict(counts={n:len(v) for n,v in fits.items()},shared=sorted(shared),extension=extended,
                joint_extension=sorted(set.intersection(*[{r for f,i,r in hits} for hits in extended.values()])))


if __name__ == '__main__':
    rows = json.loads(corpus.read_bytes())['full']
    with source.open(encoding='utf-8-sig',newline='') as fh:
        fields = {k:re.sub('[^a-z]','',r[1].lower().replace(r'\n',' ')).encode()
                  for k,r in enumerate(csv.reader(fh)) if k and len(r)>1}
    reverse = {k:v[::-1] for k,v in fields.items()}
    table = build_table()
    rng = random.Random(1954001)
    heads = rng.sample(range(37),26)
    true_rate = 8*pow(33,-1,83)%83
    plants, truth, decks = {},{},{}
    for name,row in rows.items():
        length = len(row)-1
        k = rng.choice([k for k,v in fields.items() if len(v)>=length])
        i = rng.randrange(len(fields[k])-length+1)
        truth[name] = (k,i,true_rate)
        deck = rng.sample(range(83),83)
        decks[name] = deck.copy()
        out = []
        for ch in fields[k][i:i+length]:
            a = heads[ch-97]
            b = (a+33)%83
            out.append(deck[a])
            deck[a],deck[b] = deck[b],deck[a]
            deck = deck[-8:]+deck[:-8]
        plants[name] = out
    plant = run(fields,plants,table)
    decoy = run(reverse,plants,table)
    gate = plant['shared']==[true_rate] and all(truth[n] in plant['extension'][n] for n in rows)
    target = {}
    if gate:
        for skip in (0,1):
            panels = {n:r[skip:] for n,r in rows.items()}
            for label,bank in [('forward',fields),('reverse',reverse)]:
                target[f'{skip}/{label}'] = run(bank,panels,table)
    paths = (source,corpus,Path(__file__),here/'naugam_source_loops.py',here/'naugam_source_propagation.py')
    report = dict(plant=plant,decoy=decoy,truth=truth,gate=gate,target=target,
                  coords='Raw[skip,end-16) training; last 16 previously exposed cells retrospective extension. Source offsets in normalized fields.',
                  key_hash=hashlib.sha256(json.dumps([heads,decks,33,8]).encode()).hexdigest(),
                  hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    Path(__file__).with_suffix('.json').write_text(json.dumps(report,indent=2))
    print(gate,plant['shared'], {n:len(v) for n,v in plant['extension'].items()}, decoy['shared'])
    for label,result in target.items():
        print(label,result['counts'],result['shared'])
