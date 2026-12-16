"""Class-choice necessities from full card trajectories before fitting any new opening cells."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
from crib_seed_unknown_classes import rows_for


def main():
    here=Path(__file__).resolve().parent
    corpus=here.parent/'data/corpus.json';data=json.loads(corpus.read_bytes())['full'];rows=list(data.values())
    assert sum(map(len,rows))==1036
    hf=here/'guarded_card_hall.json';pf=here/'guarded_decoder_cuts.json'
    head=json.loads(hf.read_bytes())['results'];results={}
    for seed,records in json.loads(pf.read_bytes())['results'].items():
        keys=records[-1]['witness'];tags=np.array(head[seed]['fit']['tags'])
        base=np.array(rows_for(int(seed))[0]);d=np.arange(83);d[:16]=(np.arange(16)+1)%16
        moves=np.array([base,d[base]]);inv=np.argsort(moves,axis=1)
        def step(v,c,k):
            if k is None:
                a=v[:,inv[0]];b=v[:,inv[1]];out=a|b
                out[c]=(a[c]&(tags==1))|(b[c]&(tags==2))
            else:
                out=v[:,inv[k]].copy();out[c]&=tags==k+1
            return out
        def sweep(known):
            base_domains=[];histories=[];suffixes=[];forward=[]
            for i,row in enumerate(rows):
                deck=np.argsort(keys['slots']);word=[]
                for c in row[:12]:
                    k=tags[np.flatnonzero(deck==c)[0]]-1;word.append(k);deck=deck[moves[k]]
                histories.append(word)
                pre=np.arange(83);legal=np.ones((83,83),dtype=bool)
                for c,k in zip(row,word):
                    legal[c]&=tags[pre]==k+1;pre=inv[k,pre]
                forward.append((pre,legal))
                v=np.ones_like(legal);suffix={}
                for t in range(len(row)-1,11,-1):
                    if t<32:suffix[t]=v
                    v=step(v,row[t],known.get((i,t)))
                base_domains.append(legal & v[:,pre]);suffixes.append(suffix)
            base_domains=np.array(base_domains)
            forced=[];trials=0
            for t in range(12,32):
                groups=defaultdict(list)
                for i,row in enumerate(rows):groups[int(histories[i][0]),tuple(row[1:t+1])].append(i)
                for group in groups.values():
                    if all((i,t) in known for i in group):continue
                    for k in (0,1):
                        trial=base_domains.copy()
                        for i in group:
                            v=step(suffixes[i][t],rows[i][t],k)
                            for j in range(t-1,11,-1):v=step(v,rows[i][j],known.get((i,j)))
                            pre,legal=forward[i];trial[i]=legal&v[:,pre]
                        common=np.logical_and.reduce(trial)
                        size=int(sum(maximum_bipartite_matching(csr_matrix(common),perm_type='column')>=0))
                        trials+=1
                        if size<83:forced.append(dict(raw=t,panels=[list(data)[i] for i in group],forbidden=k,
                            matched=size,empty=np.flatnonzero(~common.any(axis=1)).tolist()))
            total=int(sum(maximum_bipartite_matching(csr_matrix(np.logical_and.reduce(base_domains)),perm_type='column')>=0))
            return total,forced,trials
        known={};rounds=[]
        while True:
            total,forced,trials=sweep(known)
            rounds.append(dict(matched=total,forbidden=forced,trials=trials))
            if total<83 or not forced:break
            clash=False
            for v in forced:
                for a in v['panels']:
                    p=(list(data).index(a),v['raw'])
                    if p in known and known[p]==v['forbidden']:clash=True
                    known[p]=1-v['forbidden']
            if clash:break
        print(seed,[(x['matched'],len(x['forbidden'])) for x in rounds],flush=True)
        results[seed]=dict(rounds=rounds)
    files=[Path(__file__),hf,pf,corpus,here/'crib_seed_unknown_classes.py']
    here.joinpath('guarded_decoder_single_bits.json').write_text(json.dumps(dict(results=results,
        coordinates='raw12:32 all panels, common initial 12 class choices only; later data included in path constraints',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files})))
if __name__=='__main__':main()

