"""Independent binary-history synchronization and complete numeric-chart audit."""
import hashlib,itertools,json,math,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
LEX=[(a,b,c)for a in range(9)for b in range(a+1,9)for c in range(b+1,9)];INDEX={t:i for i,t in enumerate(LEX)}
COLEX=[None]*84
for a,b,c in LEX:COLEX[math.comb(a,1)+math.comb(b,2)+math.comb(c,3)]=(a,b,c)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def chart(order,a,b):return [(LEX if order=='lex'else COLEX)[(a*c+b)%84]for c in range(84)]
def decode_bound(key,train):
    counts=0;sync={};states={};masks=[sum(1<<a for a in t)for t in key]
    for name,row in train.items():
        history=[0]*9;known=False;sync[name]=None
        for t,c in enumerate(row):
            S=masks[c]
            if known:
                head=sorted(range(9),key=history.__getitem__,reverse=True);positions=tuple(i for i,card in enumerate(head)if S>>card&1)
                counts|=1<<INDEX[positions]
            history=[v|(((S>>a)&1)<<t)for a,v in enumerate(history)]
            if not known and len(set(history))==9:known=True;sync[name]=t+1
        states[name]=sorted(range(9),key=history.__getitem__,reverse=True)if known else None
    return counts,sync,states
def encrypt(word,key,initial):
    inverse={frozenset(t):c for c,t in enumerate(key)};head=list(initial);out=[]
    for command in word:
        chosen={head[i]for i in LEX[command+1]};out.append(inverse[frozenset(chosen)]);head.sort(key=lambda card:card not in chosen)
    return out,head
def decode(ct,key,initial):
    head=list(initial);word=[]
    for c in ct:
        chosen=set(key[c]);pos=tuple(i for i,a in enumerate(head)if a in chosen);assert pos!=(0,1,2);word.append(INDEX[pos]-1);head.sort(key=lambda a:a not in chosen)
    return word,head
def auditfit(rows,fit):
    assert fit['status']=='COMPLETE'and len(fit['records'])==4032;cuts={n:4*len(r)//5 for n,r in rows.items()};assert fit['cuts']==cuts
    train={n:r[:cuts[n]]for n,r in rows.items()};expected=[(order,a,b)for order in ['lex','colex']for a in range(84)if math.gcd(a,84)==1 for b in range(84)]
    for (order,a,b),r in zip(expected,fit['records'],strict=True):
        assert (r['order'],r['a'],r['b'])==(order,a,b)
        mask,sync,states=decode_bound(chart(order,a,b),train)
        assert mask==r['support']and mask.bit_count()==r['count']and sync==r['sync']
        assert not(mask&1) # collector head cannot occur after synchronization
    best=min(fit['records'],key=lambda r:r['count']);assert best==fit['best']
    frozen=fit['frozen'];assert digest(frozen)==fit['frozen_sha256']and frozen['parameters']==[best['order'],best['a'],best['b']]
    key=chart(*frozen['parameters']);assert key==list(map(tuple,frozen['key']))
    mask,sync,states=decode_bound(key,train);assert mask==frozen['support']and states==frozen['states']
    return key
def main():
    begin=time.monotonic();rec=json.loads((HERE/'result.json').read_bytes());sources=json.loads((HERE/'sources.json').read_bytes())
    for p,h in rec['hashes'].items():assert sha(ROOT/p)==h
    rng=random.Random(819998);sync_cases=0
    # Verify the forgetting theorem on every initial five-card order.
    for _ in range(64):
        selected=[set(rng.sample(range(5),2))for _ in range(8)];history=[0]*5
        for t,S in enumerate(selected):history=[v|(int(a in S)<<t)for a,v in enumerate(history)]
        observed=set()
        for initial in itertools.permutations(range(5)):
            head=list(initial)
            for S in selected:head.sort(key=lambda a:a not in S)
            observed.add(tuple(head))
        if len(set(history))==5:assert observed=={tuple(sorted(range(5),key=history.__getitem__,reverse=True))}
        else:assert len(observed)>1
        sync_cases+=1
    covariance=0
    for _ in range(32):
        key=chart('lex',rng.choice([a for a in range(84)if math.gcd(a,84)==1]),rng.randrange(84));left=rng.sample(range(9),9);right=rng.sample(range(9),9);word=[rng.randrange(83)for _ in range(64)]
        cardmap=dict(zip(left,right));inverse={frozenset(t):c for c,t in enumerate(key)};phi=[inverse[frozenset(cardmap[x]for x in t)]for t in key]
        a,_=encrypt(word,key,left);b,_=encrypt(word,key,right);assert b==[phi[c]for c in a];covariance+=1
    source_summary=[]
    for src,saved in zip(sources,rec['sources'],strict=True):
        assert digest(src['key'])==src['key_sha256'];key=chart(src['key']['order'],src['key']['a'],src['key']['b'])
        for n,word in src['inputs'].items():
            ct,final=encrypt(word,key,src['key']['initial']);assert ct==src['rows'][n]and decode(ct,key,src['key']['initial'])==(word,final)
            state=final
            for command in reversed(word):
                positions=LEX[command+1];order=list(positions)+[i for i in range(9)if i not in positions];prior=[None]*9
                for j,i in enumerate(order):prior[i]=state[j]
                state=prior
            assert state==src['key']['initial']
        fit=saved['fit'];frozen_key=auditfit(src['rows'],fit);assert fit['best']['count']==37
        predicted={}
        for n,word in src['inputs'].items():
            cut=fit['cuts'][n];ct,_=encrypt(word[cut:],frozen_key,fit['frozen']['states'][n]);predicted[n]=ct
            assert ct==src['rows'][n][cut:]
        assert predicted==saved['prediction']['predictions']and saved['prediction']['passed']and saved['prediction']['cells']==210
        source_summary.append(dict(minimum=37,predicted=210,parameters=fit['frozen']['parameters']))
        print('SOURCE AUDIT',src['seed'],'PASS',flush=True)
    assert rec['gate'];full=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,full.values()))==1036
    actual={}
    for external in [False,True]:
        name=f'raw{int(external)}';rows={n:r[int(external):]for n,r in full.items()};fit=rec['actual'][name];key=auditfit(rows,fit)
        errors={}
        for n,row in rows.items():
            word,_=decode(row[fit['cuts'][n]:],key,fit['frozen']['states'][n]);errors[n]=sum(not(fit['frozen']['support']>>(c+1)&1)for c in word)
        assert errors==fit['frozen_reserve_new_heads']and fit['best']['count']==81
        allsync=[v for r in fit['records']for v in r['sync'].values()];assert None not in allsync
        actual[name]=dict(minimum_forced_training_heads=81,first_minimizer=fit['frozen']['parameters'],
            minimizing_parameter_triples=sum(r['count']==81 for r in fit['records']),sync_range=[min(allsync),max(allsync)],frozen_reserve_new_head_occurrences=sum(errors.values()))
        print('ACTUAL AUDIT',name,'PASS',flush=True)
    out=dict(passed=True,synchronization_oracles=sync_cases,all_initial_orders_per_oracle=120,isomorph_covariance=covariance,
        source_forecasts=source_summary,actual=actual,result_sha256=sha(HERE/'result.json'),checker_sha256=sha(Path(__file__)),seconds=time.monotonic()-begin)
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
