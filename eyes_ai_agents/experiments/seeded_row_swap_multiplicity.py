"""Class multiplicity for a glibc-seeded base row and an optional fixed swap."""
import hashlib
import json
from pathlib import Path
import numpy as np
from numba import njit
from naugam_seed_free_heads import ROOT,WEEKS,root


@njit
def distance(p):
    u=p[0];n=1;d=0
    while u!=0:
        if u==1:d=n
        u=p[u];n+=1
    if d:return min(d,83-d) if n==83 else 0
    v=p[1];m=1
    while v!=1:v=p[v];m+=1
    return min(n,m) if n+m==83 else 0


@njit
def scan(b):
    counts=np.zeros(42,np.int64)
    for seed in range(b,b+604800):counts[distance(root(seed))]+=1
    return counts

def main():
    periods={}
    for b in WEEKS:
        hist=scan(b).tolist()
        assert sum(hist)==604800 and min(hist[1:])>0
        periods[b]=hist
        print(b,sum(hist[1:]),min(hist[1:]),max(hist[1:]))
    path=Path(__file__)
    path.with_suffix('.json').write_text(json.dumps(dict(histograms=periods,setup='First descending glibc Fisher-Yates row A, B=(0 1) after A; 0 bucket has an unaffected cycle. Unknown common deck and free heads/classes. No seed fit to plaintext.',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (path,path.with_name('naugam_seed_free_heads.py'),path.with_name('seeded_row_pair_classes.json'),ROOT/'data/corpus.json')})))
if __name__=='__main__':main()
