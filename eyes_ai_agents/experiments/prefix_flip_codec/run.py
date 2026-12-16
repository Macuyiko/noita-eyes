import collections,hashlib,itertools,json,random,sys
from pathlib import Path
import numpy as np
import numba

P=Path(__file__).resolve().parent;ROOT=P.parent.parent;sys.path.insert(0,str(ROOT))
from experiments.case_sensitive_homophony.model import build
from experiments.numeric_middle_deck.run import fit
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()

def transform(rows,h):
    result={}
    for name,row in rows.items():
        deck=list(range(83));out=[]
        for rank in row[h:]:
            out.append(deck[rank]);deck[:rank+1]=deck[:rank+1][::-1]
        result[name]=out
    return result

def plant(rows,m,h,index,seed):
    reserved=m['values'][8*len(m['values'])//10:];offset=21000+3000*index;at=offset;plain={}
    for name,row in rows.items():
        plain[name]=reserved[at:at+len(row)-h].tolist();at+=len(row)-h
        assert len(plain[name])==len(row)-h
    frequency=collections.Counter(v for row in plain.values() for v in row);groups={v:1 for v in frequency}
    while sum(groups.values())<83:
        value=max(groups,key=lambda v:(frequency[v]/(groups[v]+1),-v));groups[value]+=1
    rng=random.Random(seed);labels=list(range(83));rng.shuffle(labels);G=[0]*83;pools={};at=0
    for v in sorted(groups):
        pools[v]=labels[at:at+groups[v]];at+=groups[v]
        for card in pools[v]:G[card]=v
    C=list(range(83));rng.shuffle(C);raw={}
    for name,text in plain.items():
        deck=C[:];out=[rng.randrange(83)] if h else []
        for ch in text:
            card=rng.choice(pools[ch]);rank=deck.index(card);out.append(rank)
            deck[:rank+1]=deck[:rank+1][::-1]
        raw[name]=out
    H=[G[card] for card in C]
    derived=transform(raw,h)
    assert {name:[H[v] for v in row] for name,row in derived.items()}==plain
    return dict(seed=seed,offset=offset,C=C,G=G,H=H,rows=raw,plaintext=plain,
                key_sha256=sha(dump([C,G])),input_sha256=sha(dump(raw)),plaintext_sha256=sha(dump(plain)))

def tiny_proof():
    cases=0
    for C in itertools.permutations(range(3)):
        for G in itertools.product(range(2),repeat=3):
            H=[G[c] for c in C]
            for codes in itertools.product(range(3),repeat=4):
                actual=list(C);numeric=list(range(3));expected=[];got=[]
                for rank in codes:
                    expected.append(G[actual[rank]]);got.append(H[numeric[rank]])
                    actual[:rank+1]=reversed(actual[:rank+1]);numeric[:rank+1]=reversed(numeric[:rank+1])
                assert got==expected;cases+=1
    return cases

def accuracy(f,p,h):
    if f['status']!='HEURISTIC_CANDIDATE':return 0.
    right=0
    for name,truth in p['plaintext'].items():
        cut=2*len(p['rows'][name])//3-h
        right+=sum(a==b for a,b in zip(f['decoded'][name][cut:],truth[cut:]))
    return right/348

def main():
    cb=(ROOT/'data/corpus.json').read_bytes();rows=json.loads(cb)['full']
    assert sha(cb)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    assert sum(map(len,rows.values()))==1036
    proof=tiny_proof();assert proof==3888
    # Preflight both language resources and all passages before any fit.
    for lang in ('en','fi'):
        m=build(lang)
        for h in (0,1):
            for i in (0,1):plant(rows,m,h,i,311001+(lang=='fi')*10000+h*100+i)
    deps=[P/'run.py',P/'PLAN.md',P.parent/'case_sensitive_homophony/model.py',
          P.parent/'numeric_middle_deck/run.py',P.parent/'homophonic_language/run.py',P.parent/'homophonic_language/language.py']
    ctrlbytes=(ROOT/'experiments/omission_actual/inputs.json').read_bytes()
    assert sha(ctrlbytes)=='72d7c97ed01c1af3fdcad315c558a1fcfc04cb551a8540309b52258e5688ff28'
    control=dict(zip(rows,next(c['full'] for c in json.loads(ctrlbytes)['cases'] if c['name']=='control')))
    result=dict(corpus_sha256=sha(cb),dependencies={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in deps},
                control_sha256=sha(ctrlbytes),tiny_absorption_cases_before_target=proof,
                versions=dict(numpy=np.__version__,numba=numba.__version__),combinations=[],terminal=False)
    def save():(P/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for lang in ('en','fi'):
        m=build(lang)
        for h in (0,1):
            seed=311001+(lang=='fi')*10000+h*100
            plants=[plant(rows,m,h,i,seed+i) for i in range(2)]
            info=dict(language=lang,h=h,model={k:m[k] for k in ['alphabet','source_sha256','normalized_sha256','model_sha256']},
                      plants=plants,fits=[],admitted=False)
            result['combinations'].append(info);save()
            for i,p in enumerate(plants):
                f=fit(transform(p['rows'],h),h,m,seed+20+i*10)
                f['suffix_accuracy']=accuracy(f,p,h);info['fits'].append(f);save()
                print(lang,h,'PLANT',i,f['suffix_accuracy'],flush=True)
            info['admitted']=all(f['status']=='HEURISTIC_CANDIDATE' and f['suffix_accuracy']>=.9 for f in info['fits']);save()
            if info['admitted']:
                for name,data in [('actual',rows),('control',control)]:
                    derived=transform(data,h);info[name]=fit(derived,h,m,seed+50+(10 if name=='control' else 0))
                    info[name]['derived_sha256']=sha(dump(derived));save()
                    print(lang,h,name,'DONE',flush=True)
    result['terminal']=True;save();print('ALL TERMINAL',flush=True)

if __name__=='__main__':main()
