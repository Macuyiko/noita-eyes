import itertools,json,random,time
from core import HERE,ROOT,sha,Bits,regular,propagate
from literal import Literal
def decode(rows,key,param):
    n,d,s,k=param;answer=[]
    for row in rows:
        board=list(key);word=[]
        for t,c in enumerate(row):
            h=board.index(c)
            if h>=(n if t==0 else k):return None
            word.append(h);j=(h+d)%n;board[h],board[j]=board[j],board[h];board=board[-s:]+board[:-s]if s else board
        answer.append(word)
    return answer
def comparisons(n,d,s,F,B,H,emit):
    fast=Bits(n,d,s);literal=Literal(n,d,s)
    for name in ['forward','backward','support']:
        args=(F,B,H,emit)if name=='support'else(F,H,emit)if name=='forward'else(B,H,emit)
        assert getattr(fast,name)(*args)==getattr(literal,name)(*args),(n,d,s,F,B,H,emit,name)
def main():
    assert not(HERE/'preflight.json').exists();start=time.perf_counter();count=0
    for d,s,F,B,H,emit in itertools.product(range(3),range(3),range(8),range(8),range(8),[False,True]):
        comparisons(3,d,s,F,B,H,emit);count+=1
    assert count==9216;rng=random.Random(909000)
    for _ in range(10000):comparisons(5,rng.randrange(5),rng.randrange(5),rng.getrandbits(5),rng.getrandbits(5),rng.getrandbits(5),bool(rng.randrange(2)))
    parent=ROOT/'experiments/naugam_partner_unique/preflight.json';prior=json.loads(parent.read_bytes());reports=[];total=0
    for rec in prior['cases']:
        if rec['tag']not in ['tiny0','tiny1','tiny2','tiny4','tiny6']:continue
        n,d,s,k=rec['parameter'];rootunion=[0]*n;headunion=[[0]*len(row)for row in rec['rows']];valid=0
        for key in itertools.permutations(range(n)):
            total+=1;words=decode(rec['rows'],key,rec['parameter'])
            if words is None:continue
            valid+=1
            for q,c in enumerate(key):rootunion[c]|=1<<q
            for i,word in enumerate(words):
                for t,h in enumerate(word):headunion[i][t]|=1<<h
        out=propagate(rec['rows'],rec['parameter'],cap=64,seconds=30)
        for sweep in out['history']:
            assert all(sweep['after_roots'][c]&v==v for c,v in enumerate(rootunion))
            assert all(sweep['after_heads'][i][t]&v==v for i,row in enumerate(headunion)for t,v in enumerate(row))
        if valid:assert out['status']!='IMPOSSIBLE_RELAXATION'
        reports.append(dict(tag=rec['tag'],valid_keys=valid,status=out['status'],sweeps=len(out['history']),rows=rec['rows'],parameter=rec['parameter'],root_union=rootunion,head_union=headunion))
    assert total==15360
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());schema=json.loads((ROOT/'experiments/naugam_content_full/actual_schema.json').read_bytes());row=raw['full']['E1'];heads=[(1<<(83 if t==0 else 38))-1 for t in range(len(row))]
    for i,t,h in schema['condition']['assignments']:
        if i==0:heads[t]=1<<h
    assert not regular(row,62,[83,49,72,38],heads,(1<<83)-1)[2]
    result=dict(status='PASS',exhaustive_n3=9216,random_n5=10000,root_permutations=total,tiny=reports,N905_no_path_negative=True,seconds=time.perf_counter()-start,
                hashes={str(p.relative_to(ROOT)):sha(p)for p in [HERE/'PLAN.md',HERE/'core.py',HERE/'literal.py',HERE/'preflight.py',parent]})
    (HERE/'preflight.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k not in ['tiny','hashes']},indent=2))
if __name__=='__main__':main()
