"""Audit whether one-card paths still fit the tail after freezing actual prefix tapes."""
import hashlib
import json
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
from crib_seed_unknown_classes import rows_for


def audit(rows,moves,tags,slots,d):
    bits=[];root=np.argsort(slots)
    for row in rows:
        deck=root.copy();word=[]
        for c in row[:d]:
            h=np.flatnonzero(deck==c)[0];k=tags[h]-1;assert k>=0
            word.append(k);deck=deck[moves[k]]
        bits.append(word)
    inv=np.argsort(moves,axis=1)
    def domains(end):
        allok=np.ones((83,83),dtype=bool)
        for row,word in zip(rows,bits):
            ok=np.ones_like(allok)
            for t in range(min(end,len(row))-1,-1,-1):
                c=row[t]
                if t<d:
                    k=word[t];ok=ok[:,inv[k]]
                    ok[c]&=tags==k+1
                else:
                    v=ok[:,inv[0]];w=ok[:,inv[1]]
                    ok=v|w
                    ok[c]=(v[c]&(tags==1))|(w[c]&(tags==2))
            allok &= ok
        return allok
    out=[]
    for end in (d,max(map(len,rows))):
        ok=domains(end);m=maximum_bipartite_matching(csr_matrix(ok),perm_type='column')
        out.append(dict(horizon=end,matched=int(sum(m>=0)),frozen_ok=int(ok[np.arange(83),slots].sum()),
                        empty=np.flatnonzero(~ok.any(axis=1)).tolist()))
    if np.all(m>=0):
        repaired=np.argsort(m);stops=[]
        for row,word in zip(rows,bits):
            deck=repaired.copy()
            for t,c in enumerate(row):
                h=np.flatnonzero(deck==c)[0];k=tags[h]-1
                if k<0:break
                if t<d:assert k==word[t]
                deck=deck[moves[k]]
            else:t=len(row)
            assert t>=d;stops.append(t)
        out[-1].update(repaired_slots=m.tolist(),replay_lengths=stops,key_sha256=hashlib.sha256(bytes(repaired.tolist()+tags.tolist())).hexdigest())
    assert out[0]['frozen_ok']==83
    return out


def main():
    here=Path(__file__).resolve().parent
    corpus=here.parent/'data/corpus.json';rows=list(json.loads(corpus.read_bytes())['full'].values())
    assert sum(map(len,rows))==1036
    first=here/'guarded_card_hall.json';second=here/'guarded_prefix_join.json'
    heads=json.loads(first.read_bytes())['results'];data=json.loads(second.read_bytes())['results']
    results={}
    for seed,rec in data.items():
        tags=np.array(heads[seed]['fit']['tags']);base=np.array(rows_for(int(seed))[0])
        delta=np.arange(83);delta[:16]=(np.arange(16)+1)%16;moves=np.array([base,delta[base]])
        out=audit(rows,moves,tags,np.array(rec[-1]['slots']),12)
        # Repeated simulation in the entire physical key must retain every actual position.
        rng=np.random.default_rng(int(seed));root=rng.permutation(83);plant=[]
        for row in rows:
            deck=root.copy();ct=[]
            for h in rng.choice(np.flatnonzero(tags),len(row)):
                ct.append(int(deck[h]));deck=deck[moves[tags[h]-1]]
            plant.append(ct)
        assert audit(plant,moves,tags,np.argsort(root),12)[-1]['frozen_ok']==83
        print(seed,out[-1]['matched'],out[-1].get('replay_lengths'),flush=True);results[seed]=out
    files=(Path(__file__),corpus,first,second,here/'crib_seed_unknown_classes.py')
    here.joinpath('guarded_prefix_tail.json').write_text(json.dumps(dict(results=results,coordinates='raw0:12 physical histories frozen; all remaining raw cells per-card',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files})))
if __name__=='__main__':main()

