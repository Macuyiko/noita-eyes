"""Shrink a conflicting 24-cell tape to mandatory deviations from its extra 12 choices."""
import hashlib
import json
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
from guarded_pair_paths import unary
from crib_seed_unknown_classes import rows_for


def main():
    here=Path(__file__).resolve().parent
    corpus=here.parent/'data/corpus.json';data=json.loads(corpus.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    hfile=here/'guarded_card_hall.json';h=json.loads(hfile.read_bytes())['results']
    keys=here/'guarded_decoder_cuts.json';result={}
    for seed,records in json.loads(keys.read_bytes())['results'].items():
        slots=records[-1]['witness']['slots'];tags=np.array(h[seed]['fit']['tags'])
        b=np.array(rows_for(int(seed))[0]);d=np.arange(83);d[:16]=(np.arange(16)+1)%16
        moves=np.array([b,d[b]]);inv=np.argsort(moves,axis=1);words=[]
        for row in data.values():
            deck=np.argsort(slots);w=[]
            for c in row[:24]:
                k=int(tags[np.flatnonzero(deck==c)[0]])-1;assert k>=0
                w.append(k);deck=deck[moves[k]]
            words.append(w)
        rows=list(data.values());dom=unary(rows,moves,tags,words);matching=maximum_bipartite_matching(csr_matrix(dom),perm_type='column')
        certs=[];selected=list(np.flatnonzero(~dom.any(axis=1)))
        for c in selected:
            def possible(fixed):
                ok=np.ones(83,dtype=bool)
                for j,row in enumerate(rows):
                    v=np.ones(83,dtype=bool)
                    for t in range(len(row)-1,-1,-1):
                        if t<12 or (j,t) in fixed:
                            k=words[j][t];v=v[inv[k]]
                            if row[t]==c:v&=tags==k+1
                        else:
                            a=v[inv[0]];b=v[inv[1]]
                            v=(a&(tags==1))|(b&(tags==2)) if row[t]==c else a|b
                    ok&=v
                return np.flatnonzero(ok).tolist()
            core={(j,t) for j in range(9) for t in range(12,24)}
            assert possible(set()) and not possible(core)
            for cell in sorted(core):
                if not possible(core-{cell}):core.remove(cell)
            assert all(possible(core-{cell}) for cell in core)
            # Direct forward verification, propagating each candidate start independently.
            for p in range(83):
                for j,row in enumerate(rows):
                    states={p}
                    for t,y in enumerate(row):
                        bits=[words[j][t]] if t<12 or (j,t) in core else [0,1]
                        states={int(inv[k,u]) for u in states for k in bits if y!=c or tags[u]==k+1}
                        if not states:break
                    if not states:break
                else:raise AssertionError('forward counterexample')
            certs.append(dict(label=int(c),bits=[(list(data)[j],t,words[j][t]) for j,t in sorted(core)]))
        result[seed]=dict(matched=int(sum(matching>=0)),certificates=certs)
        print(seed,result[seed]['matched'],[(v['label'],len(v['bits'])) for v in certs],flush=True)
    files=[Path(__file__),corpus,hfile,keys,here/'guarded_pair_paths.py',here/'crib_seed_unknown_classes.py']
    here.joinpath('guarded_decoder_tape_cores.json').write_text(json.dumps(dict(results=result,
        coordinates='raw0:12 previously fixed. Listed (panel,raw index,class 0/1) add to those choices; other later choices free; all 1036 cells used.',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files})))
if __name__=='__main__':main()

