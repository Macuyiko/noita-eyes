import hashlib,json,random,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent;sys.path.insert(0,str(ROOT))
from audit import decode as baseline_decode
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()

def physical(row,deck,ops):
    state=list(deck);heads={op[0]:i for i,op in enumerate(ops)};selectors=[];replayed=[]
    for c in row:
        op=heads[state.index(c)];selectors.append(op);state=[state[i] for i in ops[op]]
        replayed.append(state[0]);assert state[0]==c
    return selectors,replayed

def periodic(row):
    out=[];n=len(row)
    for p in range(1,9):
        best=None
        for start in range(n):
            end=min(n,start+p)
            while end<n and row[end]==row[end-p]:end+=1
            if end-start<3*p:continue
            if any(all(row[t]==row[t-q] for t in range(start+q,end)) for q in range(1,p)):continue
            candidate=dict(period=p,start=start,end=end,root=row[start:start+p],length=end-start)
            if best is None or candidate['length']>best['length']:best=candidate
        out.append(best)
    return out

def main():
    positive=periodic([0,1,2,3]*4);assert positive[3]==dict(period=4,start=0,end=16,root=[0,1,2,3],length=16)
    damaged=[0,1,2,3]*4;damaged[7]=-1;assert periodic(damaged)[3] is None
    cb=(ROOT/'data/corpus.json').read_bytes();rows=json.loads(cb)['full'];kb=(ROOT/'evidence/full_fit.json').read_bytes();key=json.loads(kb)
    assert sha(cb)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276' and sum(map(len,rows.values()))==1036
    assert key['alphabet_size']==len(key['operations'])==26 and len({op[0] for op in key['operations']})==26
    decoded={};records={}
    for name,row in rows.items():
        selectors,replayed=physical(row,key['initial_deck'],key['operations']);other,fail=baseline_decode(row,key['initial_deck'],key['operations'])
        assert selectors==other==key['plaintexts'][name] and replayed==row==key['ciphertexts'][name] and fail is None
        decoded[name]=selectors;records[name]=periodic(selectors)
    rng=random.Random(307001);controls=[]
    for j in range(16):
        q=list(range(26));rng.shuffle(q);ops=[None]*26
        for old,new in enumerate(q):ops[new]=key['operations'][old]
        for name,row in rows.items():
            actual,replayed=physical(row,key['initial_deck'],ops);assert actual==[q[x] for x in decoded[name]] and replayed==row
            found=periodic(actual)
            for a,b in zip(records[name],found):
                if a is None:assert b is None
                else:assert b==dict(a,root=[q[x] for x in a['root']])
        controls.append(dict(index=j,permutation=q,key_sha256=sha(dump([key['initial_deck'],ops]))))
    out=dict(corpus_sha256=sha(cb),witness_sha256=sha(kb),code_sha256=sha(Path(__file__).read_bytes()),plan_sha256=sha((P/'PLAN.md').read_bytes()),baseline_decoder_sha256=sha((ROOT/'audit.py').read_bytes()),decoded=decoded,decoded_sha256=sha(dump(decoded)),periodic_runs=records,controls=controls)
    (P/'result.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({name:[r for r in runs if r is not None] for name,runs in records.items()}))
if __name__=='__main__':main()
