import collections,hashlib,json,math,random,re,string,sys,time,unicodedata
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'experiments/homophonic_language'))
from experiments.homophonic_language.run import anneal,layout
from language import monogram_table,score_segments
ALPHA=string.ascii_lowercase+'äöüß'+string.digits+' '
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def model():
    raw=(P/'de.txt').read_bytes();text=raw.decode('utf-8-sig')
    a=re.search(r'^\*\*\* START OF .*\*\*\*\s*$',text,re.M);b=re.search(r'^\*\*\* END OF .*\*\*\*\s*$',text,re.M)
    body=unicodedata.normalize('NFC',text[a.end():b.start()]).lower()
    body=re.sub(' +',' ',''.join(c if c in ALPHA[:-1] else ' ' for c in body)).strip()
    values=np.array([ALPHA.index(c) for c in body],np.int64);train=values[:7*len(values)//10];s=len(ALPHA)
    c1=np.bincount(train,minlength=s).astype(float)
    c2=np.bincount(train[:-1]*s+train[1:],minlength=s**2).reshape(s,s)
    c3=np.bincount((train[:-2]*s+train[1:-1])*s+train[2:],minlength=s**3).reshape((s,)*3)
    c4=np.bincount(((train[:-3]*s+train[1:-2])*s+train[2:-1])*s+train[3:],minlength=s**4).reshape((s,)*4)
    p1=(c1+.5)/(len(train)+.5*s);p2=(c2+20*p1[None,:])/(c2.sum(-1)[:,None]+20)
    p3=(c3+20*p2[None,:,:])/(c3.sum(-1)[:,:,None]+20);p4=(c4+20*p3[None,:,:,:])/(c4.sum(-1)[:,:,:,None]+20)
    quad=np.log(p4).ravel()
    return {'alphabet':ALPHA,'size':s,'values':values,'unigrams':p1,'quad_scores':quad,'source_sha256':hashlib.sha256(raw).hexdigest(),'normalized_sha256':hashlib.sha256(body.encode()).hexdigest(),'model_sha256':hashlib.sha256(quad.astype('<f8').tobytes()+p1.astype('<f8').tobytes()).hexdigest()}
def plant(rows,m,index):
    reserve=m['values'][8*len(m['values'])//10:];offset=(index+1)*len(reserve)//3;at=offset;plain={}
    for n,row in rows.items():plain[n]=reserve[at:at+len(row)-1].tolist();at+=len(row)-1;assert len(plain[n])==len(row)-1
    counts=collections.Counter(v for row in plain.values() for v in row);groups={v:1 for v in counts}
    for row in plain.values():
        for a,b in zip(row,row[1:]):
            if a==b:groups[a]=2
    assert sum(groups.values())<=83
    while sum(groups.values())<83:
        v=max(groups,key=lambda v:(counts[v]/(groups[v]+1),-v));groups[v]+=1
    rng=random.Random(334001+index);labels=list(range(83));rng.shuffle(labels);mapping=[0]*83;pools={};at=0
    for v in sorted(groups):
        pools[v]=labels[at:at+groups[v]];at+=groups[v]
        for c in pools[v]:mapping[c]=v
    raw={}
    for n,text in plain.items():
        out=[]
        for v in text:out.append(rng.choice([c for c in pools[v] if not out or c!=out[-1]]))
        raw[n]=[rng.randrange(83)]+out
    return {'offset':offset,'plaintext':plain,'raw':raw,'mapping':mapping,'key_sha256':digest(mapping),'input_sha256':digest(raw)}
def fit(rows,m,seed,label):
    train=[np.array(r[1:2*len(r)//3],np.int64) for r in rows.values()];reserve=[np.array(r[2*len(r)//3:],np.int64) for r in rows.values()]
    grams,counts,affected,sizes=layout(train);mono=monogram_table(679,m['unigrams']);records=[];started=time.monotonic()
    best=-math.inf;key=None
    for i in range(8):
        if time.monotonic()-started>=600:return {'status':'UNKNOWN_TIMEOUT','restarts':records}
        score,candidate,accepted=anneal(grams,counts,affected,sizes,m['quad_scores'],mono,m['unigrams'],250000,seed+i)
        scalar=score_segments([candidate[r] for r in train],m)['total'];assert abs(score-scalar)<1e-6
        records.append({'seed':seed+i,'score':scalar,'accepted':int(accepted),'mapping':candidate.tolist()})
        if score>best:best=score;key=candidate.copy()
    freeze={'mapping':key.tolist(),'key_sha256':digest(key.tolist()),'selected_score':best,'restarts':records,'input_sha256':digest(rows)}
    (P/f'{label}.freeze.json').write_text(json.dumps(freeze,indent=2)+'\n')
    decoded={n:key[np.array(r[1:])].tolist() for n,r in rows.items()}
    return {'status':'HEURISTIC_CANDIDATE','freeze':freeze,'decoded':decoded,'texts':{n:''.join(ALPHA[v] for v in vs) for n,vs in decoded.items()},
            'train_score':score_segments([key[r] for r in train],m),'suffix_score':score_segments([key[r] for r in reserve],m),'seconds':time.monotonic()-started}
def main():
    rows=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,rows.values()))==1036
    m=model();deps=[ROOT/'data/corpus.json',P/'PLAN.md',P/'de.txt',P/'receipt.json',P/'run.py',ROOT/'experiments/homophonic_language/run.py',ROOT/'experiments/homophonic_language/language.py',ROOT/'experiments/omission_actual/inputs.json']
    report={'hashes':{str(p.relative_to(ROOT)):sha(p) for p in deps},'model':{k:m[k] for k in ['alphabet','source_sha256','normalized_sha256','model_sha256']},'source_length':len(m['values']),'plants':[],'actual':None,'control':None,'gate':False}
    def save():(P/'result.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for i in range(2):
        p=plant(rows,m,i);report['plants'].append(p);save();f=fit(p['raw'],m,334100+10*i,f'plant{i}');p['fit']=f
        right=sum(sum(a==b for a,b in zip(f['decoded'][n][2*len(p['raw'][n])//3-1:],true[2*len(p['raw'][n])//3-1:])) for n,true in p['plaintext'].items()) if f['status']=='HEURISTIC_CANDIDATE' else 0
        p['reserve_correct']=right;p['gate']=right>=.9*348;save();print('plant',i,right,'/348',flush=True)
    report['gate']=all(p['gate'] for p in report['plants']);save()
    if report['gate']:
        ci=json.loads((ROOT/'experiments/omission_actual/inputs.json').read_text());control=dict(zip(rows,next(c['full'] for c in ci['cases'] if c['name']=='control')))
        for label,data,seed in [('actual',rows,334500),('control',control,334600)]:
            report[label]=fit(data,m,seed,label);save();print(label,report[label]['suffix_score'],flush=True)
            for n,t in report[label]['texts'].items():print(n,t,flush=True)
    report['terminal']=True;save()
if __name__=='__main__':main()
