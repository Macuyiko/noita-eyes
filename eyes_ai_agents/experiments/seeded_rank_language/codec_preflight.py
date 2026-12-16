"""Mechanical codec check only; no language fit or Noita decoding."""
import hashlib
import itertools
import json
from pathlib import Path
import random
import time
import numpy as np
import codec
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def scalar_deck(seed,n=83):
    # Integer modular multiplication independently checks Schrage arithmetic.
    state=seed;bag=list(range(n));result=[]
    while bag:
        state=(16807*state)%2147483647;uniform=float(state)*4.656612875e-10;i=int(float(len(bag))*uniform);result.append(bag[i]);bag[i]=bag[-1];bag.pop()
    return result
def ranks(deck,rows):
    out=[]
    for row in rows:
        d=list(deck);codes=[]
        for c in row:p=d.index(c);codes.append(p);d.pop(p);d.insert(0,c)
        out.extend(codes)
    return out
def first_formula(deck,row):
    pos={c:i for i,c in enumerate(deck)};seen={};result=[]
    for j,c in enumerate(row):
        if c in seen:p=sum(when>seen[c] for when in seen.values())
        else:p=len(seen)+pos[c]-sum(pos[v]<pos[c] for v in seen)
        result.append(p);seen[c]=j
    return result
def main():
    started=time.monotonic();OUT.mkdir();pos=codec.positions();assert pos.shape==(65535,83) and np.all(np.sort(pos,axis=1)==np.arange(83));permutations=0
    for seed in range(1,65536):
        deck=scalar_deck(seed);expected=[deck.index(c) for c in range(83)];assert expected==pos[seed-1].tolist();permutations+=2
    np.save(OUT/'seed_positions.npy',pos);tiny=0
    for n in range(2,6):
        rows=[word for word in itertools.product(range(n),repeat=4) if all(a!=b for a,b in zip(word,word[1:]))]
        for deck in itertools.permutations(range(n)):
            for row in rows:assert first_formula(deck,row)==ranks(deck,[row]);tiny+=1
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';names=['E1','W1','E2','W2','E3','W3','E4','W4','E5'];full=json.loads(corpus.read_text())['full'];lengths=[len(full[n])-1 for n in names];assert sum(lengths)==1027
    true_seed=34567;orientation=1;initial=scalar_deck(true_seed)[::-1];raw=[]
    for i,length in enumerate(lengths):
        d=list(initial);row=[]
        for j in range(length):p=(j*7+i*11+3)%82+1;c=d.pop(p);d.insert(0,c);row.append(c)
        raw.append(row)
    table,valid=codec.tables(pos,*codec.layout(raw));assert table.shape==(131070,1027);openings={row[0] for row in raw};expectedvalid=np.array([scalar_deck(s)[0 if o==0 else -1] not in openings for s in range(1,65536) for o in range(2)],dtype=np.bool_);assert np.array_equal(valid,expectedvalid)
    rng=random.Random(11120261103);indices=sorted(set([0,1,131068,131069,2*(true_seed-1)+orientation]+rng.sample(range(131070),64)));samples=[]
    for index in indices:
        s=index//2+1;o=index%2;deck=scalar_deck(s)
        if o:deck=deck[::-1]
        expected=ranks(deck,raw);assert valid[index]==all(v>0 for v in expected);assert table[index].tolist()==[p-1 if p>0 else 0 for p in expected];samples.append(dict(index=index,seed=s,orientation=o,valid=bool(valid[index]),deck_sha256=digest(deck),ranks_sha256=digest(expected)))
    source=ROOT/'experiments/petri_draw_sources/results/bindings.json';sourcebind=json.loads(source.read_text());assert all(sha(ROOT/'experiments/petri_draw_sources'/f)==h for f,h in sourcebind['hashes'].items());report=dict(status='PASS_CODEC_ONLY_NOT_RECOVERY',hashes={f:sha(HERE/f) for f in ['PROTOCOL.md','codec.py','codec_preflight.py']},source_bindings_sha256=sha(source),corpus_sha256=sha(corpus),positions_file_sha256=sha(OUT/'seed_positions.npy'),permutations_checked=permutations,schrage_vs_modular_seeds=65535,tiny_endpoint_trace_cases=tiny,synthetic_raw=raw,synthetic_raw_sha256=digest(raw),full_candidate_rows=131070,body_symbols=1027,valid_rows=int(valid.sum()),rank_table_sha256=hashlib.sha256(table.tobytes()).hexdigest(),valid_mask_sha256=hashlib.sha256(valid.tobytes()).hexdigest(),literal_samples=samples,literal_cells=len(samples)*1027,elapsed_seconds=time.monotonic()-started,language_fits=0,actual_fits=0,solution_claim=False)
    with (OUT/'codec_preflight.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
    print(json.dumps({k:v for k,v in report.items() if k not in ['hashes','synthetic_raw','literal_samples']}))
if __name__=='__main__':main()
