"""Remove opening decisions from N1647 and replay the reduced implication proof."""
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import numpy as np
from numba import njit
from guarded_forward_cert import SEED, domains, deficient_set, rows_for

HERE = Path(__file__).resolve().parent


@njit
def allowed(row, tape, tags, dest):
    # Each source slot carries two words indicating which card labels can start there.
    suffix = np.full((83, 2), np.uint64(0xffffffffffffffff))
    prior = np.empty_like(suffix)
    for t in range(len(row)-1,-1,-1):
        block = row[t]//64
        bit = np.uint64(1) << np.uint64(row[t]%64)
        for pos in range(83):
            for b in range(2):
                out = np.uint64(0)
                for k in range(2):
                    if tape[t] >= 0 and k != tape[t]:
                        continue
                    v = suffix[dest[k,pos],b]
                    if b == block and tags[pos] != k+1:
                        v &= ~bit
                    out |= v
                prior[pos,b] = out
        prior,suffix = suffix,prior
    return suffix


def main():
    source = HERE.parent/'data/corpus.json'
    rows = json.loads(source.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    proof = HERE/'guarded_forward_cert.json'
    layout = HERE/'guarded_card_hall.json'
    old = json.loads(proof.read_bytes())
    tags = np.array(json.loads(layout.read_bytes())['results'][SEED]['fit']['tags'])
    base = np.array(rows_for(int(SEED))[0])
    moves = np.array([base,np.where(base<16,(base+1)%16,base)])
    dest = np.argsort(moves,axis=1)
    panels = {n:np.array(row) for n,row in rows.items()}
    @lru_cache(maxsize=8192)
    def panel(n, fixed):
        tape=np.full(len(rows[n]),-1)
        for t,k in fixed:
            tape[t]=k
        return allowed(panels[n],tape,tags,dest)
    def matrix(known):
        common=np.bitwise_and.reduce([panel(n,tuple(sorted((t,k) for (a,t),k in known.items() if a==n))) for n in rows])
        cards=np.arange(83,dtype=np.uint64)
        return ((common[:,cards//64]>>(cards%64))&1).T.astype(bool)
    def replay(opening, audit=False):
        known=dict(opening)
        trace=[]
        def check(trial):
            m=matrix(trial)
            if audit:
                assert np.array_equal(m,domains(rows,trial,tags,moves))
            return deficient_set(m)
        for v in old['forced']:
            names=v['panels']; t=v['raw']; k=v['forbidden']
            # Equal header actions and equal following outputs imply identical states and inputs.
            tied=len(names)==1 or (all((n,0) in known for n in names)
                and len({known[n,0] for n in names})==1
                and all(rows[n][1:t+1]==rows[names[0]][1:t+1] for n in names))
            for group in ([names] if tied else [[n] for n in names]):
                trial={**known,**{(n,t):k for n in group}}
                cert=check(trial)
                if cert:
                    trace.append(dict(raw=t,panels=group,forbidden=k,certificate=cert))
                    known.update({(n,t):1-k for n in group})
        final=check(known)
        return final,trace
    opening={(n,t):k for n,word in old['raw0_12'].items() for t,k in enumerate(word)}
    assert replay(opening)[0]
    for n in rows:
        smaller={p:k for p,k in opening.items() if p[0]!=n}
        if replay(smaller)[0]:
            opening=smaller
    for p in list(opening):
        smaller=opening.copy()
        del smaller[p]
        if replay(smaller)[0]:
            opening=smaller
    final,trace=replay(opening,True)
    assert final
    files=[source,proof,layout,Path(__file__),HERE/'guarded_forward_cert.py',HERE/'crib_seed_unknown_classes.py']
    out=dict(seed=SEED,opening=[[n,t,k] for (n,t),k in opening.items()],trace=trace,final=final,
        coordinates='raw0 including header; full exposed 1036 observations',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
    print(out['opening'],len(trace),final)


if __name__=='__main__':
    main()
