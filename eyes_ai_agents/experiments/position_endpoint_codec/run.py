import collections,hashlib,json,random,sys
from pathlib import Path
import numpy as np
import numba
P=Path(__file__).resolve().parent;ROOT=P.parent.parent;sys.path.insert(0,str(ROOT))
from experiments.case_sensitive_homophony.model import build
from experiments.numeric_middle_deck.run import fit
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def transform(rows,h,side):
    result={}
    for n,row in rows.items():
        deck=list(range(83));out=[]
        for rank in row[h:]:
            card=deck.pop(rank);out.append(card)
            if side=='front':deck.insert(0,card)
            else:deck.append(card)
        result[n]=out
    return result
def plant(rows,m,h,side,index,seed):
    reserved=m['values'][8*len(m['values'])//10:];offset=15000+3000*index;at=offset;plain={}
    for n,row in rows.items():plain[n]=reserved[at:at+len(row)-h].tolist();at+=len(row)-h;assert len(plain[n])==len(row)-h
    freq=collections.Counter(v for row in plain.values() for v in row);groups={v:1 for v in freq}
    while sum(groups.values())<83:
        v=max(groups,key=lambda v:(freq[v]/(groups[v]+1),-v));groups[v]+=1
    rng=random.Random(seed);labels=list(range(83));rng.shuffle(labels);G=[0]*83;pools={};at=0
    for v in sorted(groups):
        pools[v]=labels[at:at+groups[v]];at+=groups[v]
        for c in pools[v]:G[c]=v
    C=list(range(83));rng.shuffle(C);raw={}
    for n,text in plain.items():
        deck=C[:];out=[rng.randrange(83)] if h else []
        for v in text:
            card=rng.choice(pools[v]);rank=deck.index(card);out.append(rank);deck.pop(rank)
            if side=='front':deck.insert(0,card)
            else:deck.append(card)
        raw[n]=out
    H=[G[c] for c in C];derived=transform(raw,h,side)
    assert {n:[H[v] for v in row] for n,row in derived.items()}==plain
    return dict(seed=seed,offset=offset,C=C,G=G,H=H,rows=raw,plaintext=plain,key_sha256=sha(dump([C,G])),input_sha256=sha(dump(raw)),plaintext_sha256=sha(dump(plain)))
def accuracy(fit,p,h):
    if fit['status']!='HEURISTIC_CANDIDATE':return 0.
    right=0
    for n,true in p['plaintext'].items():
        cut=2*len(p['rows'][n])//3-h;right+=sum(a==b for a,b in zip(fit['decoded'][n][cut:],true[cut:]))
    return right/348
def main():
    cb=(ROOT/'data/corpus.json').read_bytes();rows=json.loads(cb)['full'];assert sha(cb)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276' and sum(map(len,rows.values()))==1036
    deps=[P/'run.py',P/'PLAN.md',P.parent/'case_sensitive_homophony/model.py',P.parent/'numeric_middle_deck/run.py',P.parent/'homophonic_language/run.py',P.parent/'homophonic_language/language.py']
    result=dict(corpus_sha256=sha(cb),dependencies={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in deps},versions=dict(numpy=np.__version__,numba=numba.__version__),combinations=[],terminal=False)
    def save():(P/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for mi,lang in enumerate(('en','fi')):
        m=build(lang)
        for si,side in enumerate(('front','back')):
            for h in (0,1):
                seed=293001+mi*10000+si*1000+h*100
                plants=[plant(rows,m,h,side,i,seed+i) for i in range(2)]
                info=dict(language=lang,side=side,h=h,model={k:m[k] for k in ['alphabet','source_sha256','normalized_sha256','model_sha256']},plants=plants,fits=[],admitted=False)
                result['combinations'].append(info);save()
                for i,p in enumerate(plants):
                    derived=transform(p['rows'],h,side);f=fit(derived,h,m,seed+20+i*10);f['suffix_accuracy']=accuracy(f,p,h);info['fits'].append(f);save()
                    print(lang,side,h,'PLANT',i,'ACCURACY',f['suffix_accuracy'],flush=True)
                info['admitted']=all(f['status']=='HEURISTIC_CANDIDATE' and f['suffix_accuracy']>=.9 for f in info['fits']);save()
                if info['admitted']:
                    cp=ROOT/'experiments/omission_actual/inputs.json';ctrlbytes=cp.read_bytes();assert sha(ctrlbytes)=='72d7c97ed01c1af3fdcad315c558a1fcfc04cb551a8540309b52258e5688ff28';result['control_sha256']=sha(ctrlbytes)
                    control=dict(zip(rows,next(c['full'] for c in json.loads(ctrlbytes)['cases'] if c['name']=='control')))
                    for name,data in [('actual',rows),('control',control)]:
                        derived=transform(data,h,side);info[name]=fit(derived,h,m,seed+50+(10 if name=='control' else 0));info[name]['derived_sha256']=sha(dump(derived));save();print(lang,side,h,name,'DONE',flush=True)
    result['terminal']=True;save();print('ALL TERMINAL',flush=True)
if __name__=='__main__':main()
