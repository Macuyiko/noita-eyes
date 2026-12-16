import hashlib,json,random,re,time
from pathlib import Path
import numpy as np
from numba import njit,objmode

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
ALPHA='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz#$%*+,-.:;=?@[]^_{|}~'
SUPPORT=list(range(36))+[ALPHA.index('_')]
MAX_TRIALS=500_000_000;MAX_SECONDS=90.;MAX_SOLUTIONS=1000
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def transform(values,key,n=83,decrypt=False):
    deck=list(range(n));out=[]
    for t,c in enumerate(values):
        i=deck.index(c);shift=key[t%len(key)]+deck[0]+1
        j=(i+(-shift if decrypt else shift))%n
        out.append(deck[j]);deck[i],deck[j]=deck[j],deck[i]
    return out

@njit
def dfs(depth,raw,lens,n,period,allowed,deck,pos,key,counts,solutions,start,limit,seconds):
    if counts[2]:return
    panels=len(lens)
    if depth==period:
        counts[1]+=1
        for p in range(panels):
            d=deck[p].copy();ix=pos[p].copy()
            for t in range(period,lens[p]):
                c=raw[p,t];i=ix[c];j=(i-key[t%period]-d[0]-1)%n;a=d[j]
                if not allowed[a]:return
                d[i]=a;d[j]=c;ix[a]=i;ix[c]=j
        k=counts[3]
        if k>=len(solutions):counts[2]=3;return
        solutions[k,:]=key;counts[3]+=1
        return
    ii=np.empty(panels,np.int64);jj=np.empty(panels,np.int64)
    for ordinal in range(1,n+1):
        if counts[0]>=limit:counts[2]=1;return
        counts[0]+=1;counts[4+depth]+=1
        if counts[0]%16384==0:
            with objmode(now='float64'):
                now=time.perf_counter()
            if now-start>seconds:counts[2]=2;return
        done=0;ok=True
        for p in range(panels):
            c=raw[p,depth];i=pos[p,c];j=(i-ordinal-deck[p,0]-1)%n;a=deck[p,j]
            if not allowed[a]:ok=False;break
            ii[p]=i;jj[p]=j;deck[p,i]=a;deck[p,j]=c;pos[p,a]=i;pos[p,c]=j;done+=1
        if ok:
            key[depth]=ordinal
            dfs(depth+1,raw,lens,n,period,allowed,deck,pos,key,counts,solutions,start,limit,seconds)
        for p in range(done):
            i=ii[p];j=jj[p];a=deck[p,i];c=deck[p,j]
            deck[p,i]=c;deck[p,j]=a;pos[p,c]=i;pos[p,a]=j
        if counts[2]:return

def search(rows,n=83,period=7,support=SUPPORT,limit=MAX_TRIALS,seconds=MAX_SECONDS):
    lens=np.array(list(map(len,rows)),np.int64);raw=np.zeros((len(rows),max(lens)),np.int64)
    for p,r in enumerate(rows):raw[p,:len(r)]=r
    deck=np.tile(np.arange(n),(len(rows),1));pos=deck.copy();key=np.zeros(period,np.int64)
    allowed=np.zeros(n,np.bool_);allowed[support]=True
    counts=np.zeros(4+period,np.int64);solutions=np.zeros((MAX_SOLUTIONS,period),np.int64)
    start=time.perf_counter();dfs(0,raw,lens,n,period,allowed,deck,pos,key,counts,solutions,start,limit,seconds)
    return dict(status=['COMPLETE','UNKNOWN_TRIAL_LIMIT','UNKNOWN_TIME_LIMIT','UNKNOWN_SOLUTION_LIMIT'][counts[2]],
                counts=counts.tolist(),keys=solutions[:counts[3]].tolist(),seconds=time.perf_counter()-start)

def plant(rows,h,index,source):
    rng=random.Random(332001+index);key=[rng.randrange(1,84) for _ in range(7)]
    names=list(rows);prefixes={};cursor=index*2000;plain={};raw={}
    for name,row in rows.items():
        inputs=[]
        for t in range(7):
            parent=tuple(row[h:h+t]);edge=(parent,row[h+t])
            if edge not in prefixes:
                siblings={v for (par,_),v in prefixes.items() if par==parent}
                while ALPHA.index(source[cursor%len(source)]) in siblings:cursor+=1
                prefixes[edge]=ALPHA.index(source[cursor%len(source)]);cursor+=1
            inputs.append(prefixes[edge])
        offset=index*2000+200+names.index(name)*140
        inputs += [ALPHA.index(c) for c in source[offset:offset+len(row)-h-7]]
        assert len(inputs)==len(row)-h
        plain[name]=inputs;raw[name]=([rng.randrange(83)] if h else [])+transform(inputs,key)
    return {'h':h,'key':key,'key_sha256':digest(key),'raw':raw,'plaintext':plain,
            'input_sha256':digest(raw),'plaintext_sha256':digest(plain)}

def evaluate(raw,h):
    prefixes=[r[h:2*len(r)//3] for r in raw.values()]
    result=search(prefixes)
    freeze={'h':h,'input_sha256':digest(raw),'prefix_sha256':digest(prefixes),'search':result}
    return freeze

def finish(raw,freeze):
    # Only called after the prefix-only freeze is written.
    h=freeze['h'];outputs=[]
    for key in freeze['search']['keys']:
        values={name:transform(r[h:],key,decrypt=True) for name,r in raw.items()}
        reserve=[v for (name,r) in raw.items() for v in values[name][2*len(r)//3-h:]]
        outputs.append({'key':key,'texts':{name:''.join(ALPHA[v] for v in vs) for name,vs in values.items()},
                        'reserve_supported':sum(v in SUPPORT for v in reserve),'reserve_cells':len(reserve)})
    return outputs

def main():
    preflight=json.loads((HERE/'preflight.json').read_text())
    assert preflight['producer_sha256']==sha(Path(__file__)) and preflight['status']=='PASS'
    corpus=json.loads((ROOT/'data/corpus.json').read_text());rows=corpus['full'];assert sum(map(len,rows.values()))==1036
    # Compile before wall budgets; functional oracle lives in check.py.
    search([[1,2,3]],5,2,[0,1,2,3,4],1000,30.)
    rawsource=(ROOT/'experiments/homophonic_language/resources/en.txt').read_text(encoding='utf-8-sig')
    start=re.search(r'^\*\*\* START OF .*\*\*\*\s*$',rawsource,re.M);end=re.search(r'^\*\*\* END OF .*\*\*\*\s*$',rawsource,re.M)
    norm=re.sub(' +',' ',''.join(c if c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789' else ' ' for c in rawsource[start.end():end.start()].upper())).strip().replace(' ','_')
    source=norm[4*len(norm)//5:]
    report={'hashes':{str(p.relative_to(ROOT)):sha(p) for p in [ROOT/'data/corpus.json',HERE/'PLAN.md',Path(__file__),ROOT/'experiments/transpose_circle/source/hutton.js',ROOT/'experiments/homophonic_language/resources/en.txt',ROOT/'experiments/omission_actual/inputs.json']},
            'source_sha256':digest(source),'alphabet':ALPHA,'support':SUPPORT,'plants':[],'actual':[],'control':[],'gate':False}
    for i,h in enumerate([0,1,0,1]):
        case=plant(rows,h,i,source);freeze=evaluate(case['raw'],h)
        (HERE/f'plant_{i}_freeze.json').write_text(json.dumps(freeze,indent=2)+'\n')
        case['freeze']=freeze;case['outputs']=finish(case['raw'],freeze)
        case['gate']=freeze['search']['status']=='COMPLETE' and case['key'] in freeze['search']['keys']
        report['plants'].append(case)
        print('plant',i,h,freeze['search']['status'],freeze['search']['counts'],freeze['search']['seconds'],'gate',case['gate'],flush=True)
        (HERE/'result.json').write_text(json.dumps(report,indent=2)+'\n')
        if not case['gate']:break
    report['gate']=len(report['plants'])==4 and all(c['gate'] for c in report['plants'])
    if report['gate']:
        ci=json.loads((ROOT/'experiments/omission_actual/inputs.json').read_text());control=dict(zip(rows,next(c['full'] for c in ci['cases'] if c['name']=='control')))
        for label,raw in [('actual',rows),('control',control)]:
            for h in [0,1]:
                freeze=evaluate(raw,h);(HERE/f'{label}_{h}_freeze.json').write_text(json.dumps(freeze,indent=2)+'\n')
                outputs=finish(raw,freeze);report[label].append({'freeze':freeze,'outputs':outputs})
                print(label,h,freeze['search']['status'],freeze['search']['counts'],freeze['search']['seconds'],flush=True)
                for out in outputs:print(out,flush=True)
                (HERE/'result.json').write_text(json.dumps(report,indent=2)+'\n')
    (HERE/'result.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':main()
