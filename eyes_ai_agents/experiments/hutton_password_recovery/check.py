import hashlib,itertools,json,random,re,time
from pathlib import Path
import numpy as np
from numba import njit,objmode
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
ALPHA='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz#$%*+,-.:;=?@[]^_{|}~'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def decode(row,key,n=83,encrypt=False):
    positions={c:c for c in range(n)};out=[]
    for t,c in enumerate(row):
        front=next(c for c,i in positions.items() if i==0)
        i=positions[c];j=(i+(1 if encrypt else -1)*(key[t%len(key)]+front+1))%n
        a=next(c for c,pos in positions.items() if pos==j)
        out.append(a);positions[c],positions[a]=j,i
    return out

@njit
def scan(deck,value):
    for i in range(len(deck)):
        if deck[i]==value:return i
    return -1

@njit
def enumerate_domains(depth,raw,lens,n,period,support,decks,key,counts,solutions,start):
    if counts[2]:return
    if depth==period:
        counts[1]+=1
        for p in range(len(lens)):
            deck=decks[p].copy()
            for t in range(period,lens[p]):
                c=raw[p,t];i=scan(deck,c);j=(i-key[t%period]-deck[0]-1)%n
                if not support[deck[j]]:return
                a=deck[j];deck[i]=a;deck[j]=c
        if len(solutions)>=1000:counts[2]=3;return
        solutions.append(key.copy());return
    domain=np.ones(n,np.bool_)
    # Derive all allowable ordinals from candidate plaintext positions;
    # producer instead tests each ordinal using inverse-position arrays.
    for p in range(len(lens)):
        permitted=np.zeros(n,np.bool_);deck=decks[p];i=scan(deck,raw[p,depth])
        for j in range(n):
            if support[deck[j]]:
                ordinal=(i-j-deck[0]-1)%n
                permitted[(ordinal-1)%n]=True
        domain &= permitted
    if counts[0]+n>500_000_000:counts[2]=1;return
    counts[0]+=n;counts[4+depth]+=n
    if counts[0]%16384<n:
        with objmode(now='float64'):
            now=time.perf_counter()
        if now-start>90.:counts[2]=2;return
    for ordinal in range(1,n+1):
        if not domain[ordinal-1]:continue
        child=decks.copy()
        for p in range(len(lens)):
            i=scan(child[p],raw[p,depth]);j=(i-ordinal-child[p,0]-1)%n
            a=child[p,j];child[p,i]=a;child[p,j]=raw[p,depth]
        key[depth]=ordinal
        enumerate_domains(depth+1,raw,lens,n,period,support,child,key,counts,solutions,start)
        if counts[2]:return

def independent_search(rows,n=83,period=7,support=list(range(36))+[ALPHA.index('_')]):
    lens=np.array(list(map(len,rows)),np.int64);raw=np.zeros((len(rows),max(lens)),np.int64)
    for p,r in enumerate(rows):raw[p,:len(r)]=r
    allowed=np.zeros(n,np.bool_);allowed[support]=True
    counts=np.zeros(4+period,np.int64)
    from numba.typed import List
    solutions=List();solutions.append(np.zeros(period,np.int64));solutions.pop()
    start=time.perf_counter()
    enumerate_domains(0,raw,lens,n,period,allowed,np.tile(np.arange(n),(len(rows),1)),np.zeros(period,np.int64),counts,solutions,start)
    counts[3]=len(solutions)
    return {'counts':counts.tolist(),'keys':[k.tolist() for k in solutions],'seconds':time.perf_counter()-start}

def main():
    report=json.loads((HERE/'result.json').read_text());rows=json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,rows.values()))==1036
    for name,value in report['hashes'].items():assert sha(ROOT/name)==value
    preflight=json.loads((HERE/'preflight.json').read_text())
    assert preflight['producer_sha256']==sha(HERE/'run.py')
    assert preflight['checker_sha256']==sha(HERE/'check.pre_budget.py')
    assert report['alphabet']==ALPHA and report['support']==list(range(36))+[ALPHA.index('_')]
    for tiny in preflight['tiny_cases']:
        result=independent_search(tiny['raw'],5,2,tiny['support'])
        assert result['keys']==tiny['keys'] and result['counts']==tiny['counts']
    sourcebytes=(ROOT/'experiments/homophonic_language/resources/en.txt').read_text(encoding='utf-8-sig')
    a=re.search(r'^\*\*\* START OF .*\*\*\*\s*$',sourcebytes,re.M);b=re.search(r'^\*\*\* END OF .*\*\*\*\s*$',sourcebytes,re.M)
    norm=re.sub(' +',' ',''.join(c if c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789' else ' ' for c in sourcebytes[a.end():b.start()].upper())).strip().replace(' ','_')
    source=norm[4*len(norm)//5:];assert digest(source)==report['source_sha256']
    audited=[]
    for idx,plant in enumerate(report['plants']):
        h=[0,1,0,1][idx];rng=random.Random(332001+idx);key=[rng.randrange(1,84) for _ in range(7)]
        assert key==plant['key'] and digest(key)==plant['key_sha256']
        prefixes={};cursor=idx*2000
        for p,(name,row) in enumerate(rows.items()):
            inputs=[]
            for t in range(7):
                parent=tuple(row[h:h+t]);edge=(parent,row[h+t])
                if edge not in prefixes:
                    siblings={v for (par,_),v in prefixes.items() if par==parent}
                    while ALPHA.index(source[cursor%len(source)]) in siblings:cursor+=1
                    prefixes[edge]=ALPHA.index(source[cursor%len(source)]);cursor+=1
                inputs.append(prefixes[edge])
            offset=idx*2000+200+p*140
            inputs.extend(ALPHA.index(c) for c in source[offset:offset+len(row)-h-7])
            assert inputs==plant['plaintext'][name]
            expect=([rng.randrange(83)] if h else [])+decode(inputs,key,encrypt=True)
            assert expect==plant['raw'][name]
            assert decode(expect[h:],key)==inputs
        assert digest(plant['raw'])==plant['input_sha256'] and digest(plant['plaintext'])==plant['plaintext_sha256']
        # Compare all pairwise prefix equality indicators, no independence claim.
        names=list(rows)
        for x in names:
            for y in names:
                for t in range(1,8):
                    assert (rows[x][h:h+t]==rows[y][h:h+t])==(plant['raw'][x][h:h+t]==plant['raw'][y][h:h+t])
        audited.append((f'plant_{idx}',plant['raw'],plant['freeze'],plant['outputs']))
    gate=len(report['plants'])==4 and all(p['gate'] for p in report['plants']);assert gate==report['gate']
    if gate:
        ci=json.loads((ROOT/'experiments/omission_actual/inputs.json').read_text())
        control=dict(zip(rows,next(c['full'] for c in ci['cases'] if c['name']=='control')))
        assert len(report['actual'])==len(report['control'])==2
        for label,raw in [('actual',rows),('control',control)]:
            for entry in report[label]:audited.append((f"{label}_{entry['freeze']['h']}",raw,entry['freeze'],entry['outputs']))
    else:assert not report['actual'] and not report['control']
    receipts=[]
    for label,raw,freeze,outputs in audited:
        h=freeze['h'];prefixes=[r[h:2*len(r)//3] for r in raw.values()]
        assert digest(raw)==freeze['input_sha256'] and digest(prefixes)==freeze['prefix_sha256']
        assert json.loads((HERE/f'{label}_freeze.json').read_text())==freeze
        result=freeze['search'];checked=None
        if result['status']=='COMPLETE':
            checked=independent_search(prefixes)
            assert checked['keys']==result['keys'] and checked['counts']==result['counts']
        for output,key in zip(outputs,result['keys']):
            assert output['key']==key
            values={name:decode(row[h:],key) for name,row in raw.items()}
            assert output['texts']=={name:''.join(ALPHA[v] for v in vs) for name,vs in values.items()}
            assert all(v in report['support'] for name,row in raw.items() for v in values[name][:2*len(row)//3-h])
            reserve=[v for name,row in raw.items() for v in values[name][2*len(row)//3-h:]]
            assert output['reserve_cells']==348 and output['reserve_supported']==sum(v in report['support'] for v in reserve)
        assert len(outputs)==len(result['keys'])
        receipts.append({'profile':label,'independent':checked})
        print('audit',label,'PASS',None if checked is None else checked['seconds'],flush=True)
    receipt={'status':'PASS','result_sha256':sha(HERE/'result.json'),'checker_sha256':sha(Path(__file__)),
             'preflight_sha256':sha(HERE/'preflight.json'),'profiles':receipts,'scope':'Independent full domain-intersection enumeration for COMPLETE profiles; no exclusion for UNKNOWN.'}
    (HERE/'check.json').write_text(json.dumps(receipt,indent=2)+'\n')

if __name__=='__main__':main()
