from pathlib import Path
import collections,hashlib,itertools,json,random,sys,urllib.request
import numpy as np
import numba

P=Path(__file__).resolve().parent;R=P.parent.parent;sys.path.insert(0,str(R));sys.path.insert(0,str(P))
from engine import forward,inverse
from experiments.case_sensitive_homophony.model import build
from experiments.numeric_middle_deck.run import fit
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda v:json.dumps(v,sort_keys=True,separators=(',',':')).encode()

def plant(m,index,seed):
    offset=27000+2000*index;reserved=m['values'][8*len(m['values'])//10:]
    plain=reserved[offset:offset+1027].tolist();assert len(plain)==1027
    counts=collections.Counter(plain);alloc={v:1 for v in counts}
    while sum(alloc.values())<83:
        v=max(alloc,key=lambda x:(counts[x]/(alloc[x]+1),-x));alloc[v]+=1
    rng=random.Random(seed);ids=list(range(83));rng.shuffle(ids);key=[0]*83;pools={};at=0
    for ch in sorted(alloc):
        pools[ch]=ids[at:at+alloc[ch]];at+=alloc[ch]
        for token in pools[ch]:key[token]=ch
    text=[rng.choice(pools[ch]) for ch in plain];last=forward(text);got,lengths=inverse(last)
    assert got==text
    return dict(seed=seed,offset=offset,key=key,plaintext=plain,tokens=text,column=last,
                key_sha256=sha(dump(key)),input_sha256=sha(bytes(last)),token_sha256=sha(bytes(text)),factor_lengths=lengths)

def main():
    paper=P/'paper.html'
    with urllib.request.urlopen('https://arxiv.org/html/1201.3077v1',timeout=30) as response:paper.write_bytes(response.read())
    tiny=0
    for n in range(1,7):
        for text in itertools.product(range(3),repeat=n):
            assert inverse(forward(text))[0]==list(text)
            restored,_=inverse(text);assert forward(restored)==list(text);tiny+=1
    assert tiny==1092
    cp=R/'data/corpus.json';raw=cp.read_bytes();rows=json.loads(raw)['full'];assert sum(map(len,rows.values()))==1036
    pending={}
    for lang in ['en','fi']:
        m=build(lang);pending[lang]=[plant(m,i,317001+(lang=='fi')*10000+i) for i in [0,1]]
    deps=[cp,P/'PLAN.md',Path(__file__),P/'engine.py',paper,R/'experiments/case_sensitive_homophony/model.py',
          R/'experiments/numeric_middle_deck/run.py',R/'experiments/homophonic_language/run.py',R/'experiments/homophonic_language/language.py',
          R/'experiments/joined_bwt_near_controls/result.json',R/'experiments/omission_actual/inputs.json']
    result=dict(hashes={str(p.relative_to(R)):sha(p.read_bytes()) for p in deps},tiny_bidirectional_cases=tiny,
                coordinates='raw0based headerinclusive halfopen; decoded whole-joined0based; cut684/reserve343',
                versions=dict(numpy=np.__version__,numba=numba.__version__),combinations=[],terminal=False)
    def save():(P/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for lang in ['en','fi']:
        m=build(lang);entry=dict(language=lang,model={k:m[k] for k in ['alphabet','source_sha256','normalized_sha256','model_sha256']},plants=pending[lang],fits=[],admitted=False)
        result['combinations'].append(entry);save()
        for i,p in enumerate(entry['plants']):
            f=fit({'joined':p['tokens']},0,m,317101+(lang=='fi')*10000+i*10)
            f['suffix_accuracy']=sum(a==b for a,b in zip(f['decoded']['joined'][684:],p['plaintext'][684:]))/343 if f['status']=='HEURISTIC_CANDIDATE' else 0
            entry['fits'].append(f);save();print(lang,'plant',i,f['suffix_accuracy'],flush=True)
        entry['admitted']=all(f['status']=='HEURISTIC_CANDIDATE' and f['suffix_accuracy']>=.9 for f in entry['fits']);save()
    ci=json.loads((R/'experiments/omission_actual/inputs.json').read_text());assert next(x['full'] for x in ci['cases'] if x['name']=='actual')==list(rows.values())
    control=dict(zip(rows,next(x['full'] for x in ci['cases'] if x['name']=='control')))
    for entry in result['combinations']:
        if not entry['admitted']:continue
        lang=entry['language'];m=build(lang)
        for name,data in [('actual',rows),('control',control)]:
            column=[v for row in data.values() for v in row[1:]];assert len(column)==1027
            text,lengths=inverse(column);assert len(text)==1027 and forward(text)==column
            f=fit({'joined':text},0,m,317201+(lang=='fi')*10000+(10 if name=='control' else 0))
            entry[name]=dict(column_sha256=sha(bytes(column)),tokens=text,token_sha256=sha(bytes(text)),factor_lengths=lengths,fit=f)
            save();print(lang,name,'DONE',flush=True)
    result['terminal']=True;save()
if __name__=='__main__':main()
