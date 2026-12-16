"""Run full-catalog planted retrieval and equal-length word-order controls."""
from collections import defaultdict,Counter
from pathlib import Path
from hashlib import sha256
import csv,json,random,re
from word_start_memory import chunks,fixed,control
from word_prefix_reset_fields import tokenize

def permute(text,seed):
    words=re.findall(r'[^\W\d_]+',text.replace(r'\n',' ').casefold(),re.UNICODE)
    if not seed:return ' '.join(words)
    rng=random.Random(sha256((' '.join(words)+str(seed)).encode()).digest())
    groups=defaultdict(list)
    for i,w in enumerate(words):groups[len(w)].append(i)
    for ids in groups.values():
        vals=[words[i] for i in ids];rng.shuffle(vals)
        for i,v in zip(ids,vals):words[i]=v
    return ' '.join(words)

def scan(fields,langs,targets,visible,seed):
    stats=defaultdict(Counter);top=defaultdict(list)
    for col,lang in enumerate(langs,1):
        for field in fields:
            if len(field)<=col:continue
            edges,starts=tokenize(permute(field[col],seed),visible)
            for name,(ct,modes) in targets.items():
                if len(edges)<len(ct):continue
                for start in starts:
                    if start+len(ct)>len(edges):break
                    ws=chunks(edges,start,ct)
                    for rule in modes:
                        key=name+'_'+rule
                        pre,full,pred=fixed(ws,len(ct)*2//3,rule)
                        st=stats[key];st['total']+=1;st['prefix']+=pre;st['fits']+=full
                        if full and pred:
                            st['predictive']+=1
                            if pred>st['best']:st['best']=pred;top[key]=[]
                            if pred==st['best']:top[key].append((lang,field[0],start,pred))
    return dict(stats=dict(stats),best=dict(top))

if __name__=="__main__":
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'book_source/resources/common.csv',here/'word_start_memory.py',here/'word_prefix_reset_fields.py',Path(__file__)]
    panels={n:(w[1:],('alternate','previous_length')) for n,w in json.loads(files[0].read_bytes())['full'].items()}
    with files[1].open(encoding='utf-8-sig',newline='') as fh:
        reader=csv.reader(fh);langs=next(reader)[1:12];fields=list(reader)
    out={}
    for visible in (True,False):
        rng=random.Random(2016);targets=panels.copy();sources={}
        for rule,fn in [('alternate','bookdesc00'),('previous_length','bookdesc01')]:
            text=next(v[1] for v in fields if v[0]==fn);edges,_=tokenize(text,visible)
            ws=chunks(edges,0,[0]*98)
            ct=[b for w in control(ws,rule,rng) for a,b in w]
            sources['plant_'+rule]=(ct,(rule,))
        actual=scan(fields,langs,targets|sources,visible,0)
        plant_scores={}
        for rule,fn in [('alternate','bookdesc00'),('previous_length','bookdesc01')]:
            k='plant_'+rule+'_'+rule
            plant_scores[rule]=actual['best'][k]
            assert any(lang=='en' and field==fn and start==0 for lang,field,start,_ in plant_scores[rule])
        decoys=[]
        for seed in range(1,5):
            shuffled=scan(fields,langs,panels,visible,seed)
            assert all(st['total']==actual['stats'][key]['total'] for key,st in shuffled['stats'].items())
            decoys.append(dict(best=max(st['best'] for st in shuffled['stats'].values()),predictive=sum(st['predictive'] for st in shuffled['stats'].values())))
        print(visible,plant_scores,decoys,flush=True)
        out[str(visible)]=dict(plants=plant_scores,decoy_scores=decoys,actual=actual)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,coords='Same raw1 candidates, per-panel tables, last-third test and both memory rules as word_start_memory. Four equal-budget controls preserve each field word lengths by position, complete word multiset and all CT. Blind catalog scan on four planted excerpts from named English fields; benchmark previously used in this research.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
