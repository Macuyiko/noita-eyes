import collections,hashlib,json,random,sys
from pathlib import Path
import numpy as np
import numba
from model import build
P=Path(__file__).resolve().parent;ROOT=P.parent.parent;sys.path.insert(0,str(ROOT))
from experiments.numeric_middle_deck.run import fit
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def plant(rows,m,index,seed):
    reserved=m['values'][8*len(m['values'])//10:];offset=23000+3000*index;at=offset;plain={}
    for n,row in rows.items():plain[n]=reserved[at:at+len(row)-1].tolist();at+=len(row)-1;assert len(plain[n])==len(row)-1
    counts=collections.Counter(v for row in plain.values() for v in row);groups={v:1 for v in counts}
    for row in plain.values():
        for a,b in zip(row,row[1:]):
            if a==b:groups[a]=2
    assert sum(groups.values())<=83
    while sum(groups.values())<83:
        v=max(groups,key=lambda v:(counts[v]/(groups[v]+1),-v));groups[v]+=1
    rng=random.Random(seed);labels=list(range(83));rng.shuffle(labels);mapping=[0]*83;pools={};at=0
    for v in sorted(groups):
        pool=labels[at:at+groups[v]];at+=groups[v];pools[v]=pool
        for c in pool:mapping[c]=v
    raw={}
    for n,text in plain.items():
        out=[]
        for v in text:out.append(rng.choice([c for c in pools[v] if not out or c!=out[-1]]))
        raw[n]=[rng.randrange(83)]+out
    return dict(seed=seed,offset=offset,plaintext=plain,rows=raw,mapping=mapping,key_sha256=sha(dump(mapping)),input_sha256=sha(dump(raw)),plaintext_sha256=sha(dump(plain)))
def accuracy(fit,p):
    if fit['status']!='HEURISTIC_CANDIDATE':return 0.
    right=0
    for n,true in p['plaintext'].items():
        cut=2*len(p['rows'][n])//3-1;right+=sum(a==b for a,b in zip(fit['decoded'][n][cut:],true[cut:]))
    return right/348
def main():
    cb=(ROOT/'data/corpus.json').read_bytes();rows=json.loads(cb)['full'];assert sha(cb)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276' and sum(map(len,rows.values()))==1036
    deps=[P/'run.py',P/'model.py',P/'PLAN.md',P.parent/'numeric_middle_deck/run.py',P.parent/'homophonic_language/run.py',P.parent/'homophonic_language/language.py']
    result=dict(corpus_sha256=sha(cb),dependencies={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in deps},versions=dict(numpy=np.__version__,numba=numba.__version__),combinations=[],terminal=False)
    def save():(P/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for mi,lang in enumerate(('en','fi')):
        m=build(lang);plants=[plant(rows,m,i,292001+mi*1000+i) for i in range(2)]
        info=dict(language=lang,model={k:m[k] for k in ['alphabet','source_sha256','normalized_sha256','model_sha256']},plants=plants,fits=[],admitted=False);result['combinations'].append(info);save()
        print(lang,'SOURCES FROZEN',len(m['alphabet']),flush=True)
        for i,p in enumerate(plants):
            f=fit({n:row[1:] for n,row in p['rows'].items()},1,m,292100+mi*1000+i*10);f['suffix_accuracy']=accuracy(f,p);info['fits'].append(f);save()
            print(lang,'PLANT',i,'ACCURACY',f['suffix_accuracy'],flush=True)
        info['admitted']=all(f['status']=='HEURISTIC_CANDIDATE' and f['suffix_accuracy']>=.9 for f in info['fits']);save()
        if info['admitted']:
            cp=ROOT/'experiments/omission_actual/inputs.json';controlbytes=cp.read_bytes();assert sha(controlbytes)=='72d7c97ed01c1af3fdcad315c558a1fcfc04cb551a8540309b52258e5688ff28'
            ctrl=next(c['full'] for c in json.loads(controlbytes)['cases'] if c['name']=='control');control=dict(zip(rows,ctrl));result['control_sha256']=sha(controlbytes)
            for name,data in [('actual',rows),('control',control)]:
                body={n:row[1:] for n,row in data.items()};info[name]=fit(body,1,m,292500+mi*1000+(100 if name=='control' else 0));save();print(lang,name,'DONE',flush=True)
    result['terminal']=True;save();print('ALL TERMINAL',flush=True)
if __name__=='__main__':main()
