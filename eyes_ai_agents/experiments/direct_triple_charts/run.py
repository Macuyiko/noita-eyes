import hashlib,itertools,json,math,random,time
from pathlib import Path
import prototype as P
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
UNITS=[a for a in range(84)if math.gcd(a,84)==1];INDEX={t:i for i,t in enumerate(P.TRIPLES)}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def evaluate(key,train,save_states=False):
    selected=[set(t)for t in key];bits=0;sync={};states={}
    for n,row in train.items():
        groups=[list(range(9))];known=False;sync[n]=None
        for t,c in enumerate(row):
            S=selected[c]
            if known:
                head=[g[0]for g in groups];positions=tuple(i for i,x in enumerate(head)if x in S);bits|=1<<INDEX[positions]
            groups=[part for chosen in [True,False]for group in groups if (part:=[x for x in group if (x in S)==chosen])]
            if not known and all(len(g)==1 for g in groups):known=True;sync[n]=t+1
        states[n]=[g[0]for g in groups]if known else None
    return bits,sync,states if save_states else None
def fit(rows,name):
    begin=time.monotonic();cuts={n:4*len(r)//5 for n,r in rows.items()};train={n:r[:cuts[n]]for n,r in rows.items()};records=[];best=None
    for order in ['lex','colex']:
        for a in UNITS:
            for b in range(84):
                if time.monotonic()-begin>=120:return dict(status='UNKNOWN',records=records,seconds=time.monotonic()-begin)
                key=P.chart(order,a,b);bits,sync,_=evaluate(key,train);count=bits.bit_count();rec=dict(order=order,a=a,b=b,support=bits,count=count,sync=sync);records.append(rec)
                if best is None or count<best['count']:best=rec
        print(name,order,'minimum',best['count'],'seconds',round(time.monotonic()-begin,2),flush=True)
    key=P.chart(best['order'],best['a'],best['b']);bits,sync,states=evaluate(key,train,True);assert bits==best['support']
    frozen=dict(parameters=[best['order'],best['a'],best['b']],key=key,support=bits,states=states)
    return dict(status='COMPLETE',records=records,best=best,cuts=cuts,frozen=frozen,frozen_sha256=digest(frozen),seconds=time.monotonic()-begin)
def predict(src,fit):
    if fit['status']!='COMPLETE':return dict(passed=False,reason='incompletefit')
    key=list(map(tuple,fit['frozen']['key']));predictions={}
    for n,word in src['inputs'].items():
        state=fit['frozen']['states'][n]
        if state is None:return dict(passed=False,reason='unsynchronized')
        cut=fit['cuts'][n];ct,_=P.encrypt(word[cut:],key,state);predictions[n]=ct
    truth={n:r[fit['cuts'][n]:]for n,r in src['rows'].items()};return dict(passed=predictions==truth,predictions=predictions,cells=sum(map(len,truth.values())))
def source(full,seed,order,external):
    rng=random.Random(seed);a=rng.choice(UNITS);b=rng.randrange(84);key=P.chart(order,a,b);initial=rng.sample(range(9),9);alphabet=rng.sample(range(83),37);inputs={};rows={}
    for n,r in full.items():
        word=[rng.choice(alphabet)for _ in r[int(external):]];ct,final=P.encrypt(word,key,initial)
        assert P.decrypt(ct,key,initial)==(word,final)and P.reverse(word,final)==initial
        inputs[n]=word;rows[n]=ct
    assert len({c for r in rows.values()for c in r})==84 and len({c for w in inputs.values()for c in w})==37
    modelkey=dict(order=order,a=a,b=b,initial=initial,alphabet=alphabet)
    return dict(seed=seed,external=external,rows=rows,inputs=inputs,key=modelkey,key_sha256=digest(modelkey))
def main():
    begin=time.monotonic();rng=random.Random(819999)
    for i in range(256):
        key=P.chart(['lex','colex'][i%2],rng.choice(UNITS),rng.randrange(84));head=rng.sample(range(9),9);word=[rng.randrange(83)for _ in range(64)]
        ct,final=P.encrypt(word,key,head);assert P.decrypt(ct,key,head)==(word,final)and P.reverse(word,final)==head and all(a!=b for a,b in zip(ct,ct[1:]))
    for i in range(32):
        key=P.chart('lex',rng.choice(UNITS),rng.randrange(84));rename=rng.sample(range(9),9);other=[tuple(sorted(rename[x]for x in t))for t in key];head=rng.sample(range(9),9);word=[rng.randrange(83)for _ in range(64)]
        assert P.encrypt(word,key,head)[0]==P.encrypt(word,other,[rename[x]for x in head])[0]
    corpus=ROOT/'data/corpus.json';full=json.loads(corpus.read_bytes())['full'];assert sum(map(len,full.values()))==1036
    sources=[source(full,819000+i,['lex','colex'][i],bool(i))for i in range(2)];sourcefits=[];gate=True
    (HERE/'sources.json').write_text(json.dumps(sources,indent=2)+'\n')
    for i,src in enumerate(sources):
        f=fit(src['rows'],f'source{i}');p=predict(src,f);sourcefits.append(dict(fit=f,prediction=p));print('SOURCE',i,'gate',p['passed'],'minimum',f.get('best',{}).get('count'),flush=True)
        if not p['passed']:gate=False;break
    actual={}
    if gate:
        for external in [False,True]:
            rows={n:r[int(external):]for n,r in full.items()};name=f'raw{int(external)}';f=fit(rows,name)
            if f['status']=='COMPLETE':
                key=P.chart(*f['frozen']['parameters']);reserve={}
                for n,row in rows.items():
                    state=f['frozen']['states'][n];word,_=P.decrypt(row[f['cuts'][n]:],key,state);used=f['frozen']['support']
                    reserve[n]=sum(not(used>>(command+1)&1)for command in word)
                f['frozen_reserve_new_heads']=reserve
            actual[name]=f
    paths=[corpus,HERE/'PLAN.md',HERE/'run.py',HERE/'prototype.py',HERE/'sources.json']
    result=dict(gate=gate,sources=sourcefits,actual=actual,seconds=time.monotonic()-begin,hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p)for p in paths})
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n');print('DONE',round(result['seconds'],3),flush=True)
if __name__=='__main__':main()
