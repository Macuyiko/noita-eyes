import hashlib
import itertools as it
import json
import random
import time
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def replay(words,key,param):
    p,d,s,k=param; rows=[]
    for word in words:
        board=list(key); loc=[board.index(a) for a in range(p)]; clock=0; row=[]
        for head in word:
            x=(head-clock)%p; c=board[x]; row.append(c); y=(x+d)%p; a=board[y]
            board[x],board[y]=board[y],board[x]; loc[c],loc[a]=y,x; clock=(clock+s)%p
        rows.append(row)
    return rows

def valid(rows,key,param):
    p,d,s,k=param
    for row in rows:
        board=list(key); loc=[board.index(a) for a in range(p)]; clock=0
        for c in row:
            x=loc[c]
            if (x+clock)%p>=k: return False
            y=(x+d)%p; a=board[y]; board[x],board[y]=board[y],board[x]; loc[c],loc[a]=y,x; clock=(clock+s)%p
    return True

def graph(rows):
    index={():0}; edges=[]
    for row in rows:
        word=()
        for c in row:
            new=word+(c,)
            if new not in index:
                index[new]=len(index); edges.append((index[word],c,index[new]))
            word=new
    return index,edges

def check_primal(rows,param,value):
    p,d,s,k=param; nodes,edges=graph(rows); n=len(nodes); x=value[:n*p*p].reshape(n,p,p)
    z=value[n*p*p:].reshape(len(edges),p-1,k)
    error=max(0,float(-value.min()),float(value.max()-1),float(abs(x.sum(axis=1)-1).max()),float(abs(x.sum(axis=2)-1).max()))
    for e,(node,c,child) in enumerate(edges):
        error=max(error,float(abs(x[node,c,k:]).max()),float(abs(z[e].sum(axis=0)-x[node,c,:k]).max()))
        expected=x[node].copy(); others=[a for a in range(p) if a!=c]
        for h in range(k):
            head=x[node,c,h]; partner=(h+d)%p; expected[c,h]-=head; expected[c,partner]+=head
            for j,a in enumerate(others):
                flow=z[e,j,h]; error=max(error,float(flow-x[node,a,partner]))
                expected[a,partner]-=flow; expected[a,h]+=flow
        error=max(error,float(abs(np.roll(expected,s,axis=1)-x[child]).max()))
    assert error<1e-6,error
    return error

def main():
    start=time.monotonic(); result=json.loads((HERE/'result.json').read_bytes()); controls=json.loads((HERE/'controls.json').read_bytes())
    for name,digest in result['hashes'].items(): assert sha(ROOT/name)==digest
    param=result['parameter']; archive=np.load(HERE/'primal.npz'); checked=0; brute_keys=0
    for case,source in enumerate(controls):
        rng=random.Random(source['seed']); key=rng.sample(range(7),7); words=[[rng.randrange(3) for _ in range(24)] for _ in range(3)]
        assert key==source['key'] and words==source['words'] and replay(words,key,param)==source['full']
        train=[r[:18] for r in source['full']]; assert train==source['train']
        positives=[]; negatives=[]
        for key_tuple in it.permutations(range(7)):
            brute_keys+=1
            if valid(train,key_tuple,param): positives.append(list(key_tuple))
            if valid(source['negative'],key_tuple,param): negatives.append(list(key_tuple))
        assert positives==source['valid_keys'] and not negatives
        a,t,old,new=source['corruption']; mutated=[r[:] for r in train]; assert mutated[a][t]==old; mutated[a][t]=new
        assert mutated==source['negative'] and all(x!=y for row in mutated for x,y in zip(row,row[1:]))
        for rec in result['results'][2*case:2*case+2]:
            assert len(rec['calls'])==1 if rec['name'].startswith('positive') else len(rec['calls'])==17
            for call in rec['calls']:
                if call['status']==0:
                    checked+=1; check_primal(rec['rows'],param,archive[f"{rec['name']}_{call['trial']}"])
                else: assert call['status']==2
            if rec['key'] is not None:
                assert rec['key'] in positives and valid(rec['rows'],rec['key'],param)
                prediction=replay(words,rec['key'],param)
                assert rec['reserve_matches']==sum(x==y for r,s in zip(prediction,source['full']) for x,y in zip(r[18:],s[18:]))
                assert rec['exact_source_key']==(rec['key']==source['key'])
        checked+=1; check_primal(train,param,archive[f'truth{case}'])
    audit=dict(status='PASS',brute_root_keys=brute_keys,primal_checks=checked,
               positive_unique=[len(c['valid_keys'])==1 for c in controls],reserve=[result['results'][2*i]['reserve_matches'] for i in range(2)],
               seconds=time.monotonic()-start,hashes={str(p.relative_to(ROOT)):sha(p) for p in [HERE/'run.py',HERE/'check.py',HERE/'result.json',HERE/'controls.json',HERE/'primal.npz',ROOT/'data/corpus.json']})
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n'); print(audit,flush=True)

if __name__=='__main__': main()
