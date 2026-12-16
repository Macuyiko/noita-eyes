from pathlib import Path
import collections,csv,hashlib,html,io,itertools,json,random,re,unicodedata
import numpy as np
from numba import njit

P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
r=json.loads((P/'result.json').read_text(encoding='utf-8'));assert r['terminal']
for name,digest in r['hashes'].items():assert sha((R/name).read_bytes())==digest
rows=json.loads((R/'data/corpus.json').read_text())['full'];assert sum(map(len,rows.values()))==1036
ci=json.loads((R/'experiments/omission_actual/inputs.json').read_text())
control=dict(zip(rows,next(c['full'] for c in ci['cases'] if c['name']=='control')))
reader=csv.reader(io.StringIO((R/'experiments/book_source/resources/common.csv').read_text(encoding='utf-8-sig'),newline=''))
header=next(reader);assert header.count('en')==1;en=header.index('en');fields={}
for row in reader:
    if row and ('book' in row[0].lower() or 'tablet' in row[0].lower()):assert row[0] not in fields;fields[row[0]]=row[en]
assert len(fields)==63

def normalized(text,mode):
    text=html.unescape(unicodedata.normalize('NFC',text).lower())
    for code,value in [('n','\n'),('r','\r'),('t','\t')]:text=text.replace('\\'+code,value)
    out=[];i=0
    while i<len(text):
        if text[i]=='<':
            end=text.find('>',i+1)
            if end>=0:i=end+1;continue
        out.append(text[i]);i+=1
    text=''.join(out)
    if mode=='letters':return ''.join(c for c in text if 'a'<=c<='z')
    if mode=='space':return ' '.join(''.join(c if 'a'<=c<='z' else ' ' for c in text).split())
    assert mode=='printable';return ' '.join(text.split())

def rules(a,b,same):
    pa=[];pb=[]
    for text,out in [(a,pa),(b,pb)]:
        seen={}
        for i,v in enumerate(text):out.append(seen.get(v,-1));seen[v]=i
    out=[]
    for i in range(1,len(a)):
        for j in range(i+1 if same else 1,len(b)):
            for k in range(min(len(a)-i+1,len(b)-j+1)):
                x=pa[i-1+k]-i+1 if pa[i-1+k]>=i-1 else -1
                y=pb[j-1+k]-j+1 if pb[j-1+k]>=j-1 else -1
                if x!=y:out.append((i,j,k));break
    return out

@njit
def predicate(data,sa,sb,la,lb,rr):
    lcp=np.zeros((la+1,lb+1),dtype=np.int16)
    for i in range(la-1,-1,-1):
        for j in range(lb-1,-1,-1):
            if data[sa+i]==data[sb+j]:lcp[i,j]=1+lcp[i+1,j+1]
    for i,j,k in rr:
        if lcp[i,j]>=k:return False
    return True

def inspect(pool,raw,saved,truth=None):
    names=list(raw);offset={};flat=[]
    for field,text in sorted(pool.items()):offset[field]=len(flat);flat.extend(map(ord,text))
    data=np.array(flat,dtype=np.int64);rrcache={};lengths={n:len(x) for n,x in raw.items()}
    def evaluate(a,ia,b,ib,certificate):
        fa,sa=saved['candidates'][a][ia];fb,sb=saved['candidates'][b][ib];key=a+'/'+b
        if key not in rrcache:
            rs=rules(raw[a],raw[b],a==b);rrcache[key]=(set(rs),np.array(rs,dtype=np.int64).reshape((-1,3)))
        choices,array=rrcache[key]
        if certificate is None:assert predicate(data,offset[fa]+sa,offset[fb]+sb,lengths[a],lengths[b],array)
        else:
            i,j,k=certificate;assert (i,j,k) in choices
            left=pool[fa][sa+i:sa+i+k];right=pool[fb][sb+j:sb+j+k]
            assert len(left)==len(right)==k and left==right
    for n in names:
        candidates=[[f,s] for f,t in sorted(pool.items()) for s in range(max(0,len(t)-lengths[n]+1))]
        assert candidates==saved['candidates'][n]
        assert len(saved['selfcases'][n])==len(candidates)
        for i,certificate in enumerate(saved['selfcases'][n]):evaluate(n,i,n,i,certificate)
        assert saved['domains'][n]==[i for i,v in enumerate(saved['selfcases'][n]) if v is None]
    for key,certificate in saved['checks'].items():
        a,b=key.split('/');na,ia=a.split(':');nb,ib=b.split(':');evaluate(na,int(ia),nb,int(ib),certificate)
    assert len(saved['checks'])<=100000 and saved['nodes']<=10001
    if saved['status']=='RELAXATION_WITNESS':
        witness=saved['witness'];assert set(witness)==set(names)
        for n,i in witness.items():
            assert i in saved['domains'][n]
            field,start=saved['candidates'][n][i]
            assert saved['passages'][n]==pool[field][start:start+lengths[n]]
        for ai,a in enumerate(names):
            for b in names[ai:]:evaluate(a,witness[a],b,witness[b],None)
    elif saved['status']=='COMPLETE_UNSAT':
        def replay(domains):
            if not domains:return True
            name=min(domains,key=lambda n:(len(domains[n]),n))
            for x in domains[name]:
                updated={}
                for other,values in domains.items():
                    if other==name:continue
                    kept=[]
                    for y in values:
                        a,ia,b,ib=(name,x,other,y) if names.index(name)<names.index(other) else (other,y,name,x)
                        key=f'{a}:{ia}/{b}:{ib}';assert key in saved['checks']
                        if saved['checks'][key] is None:kept.append(y)
                    if not kept:break
                    updated[other]=kept
                else:
                    if replay(updated):return True
            return False
        assert not replay(saved['domains'])
    else:assert saved['status'] in ['UNKNOWN_PAIRS','UNKNOWN_NODES','UNKNOWN_TIME']
    if truth is not None:
        ids={n:saved['candidates'][n].index(truth[n]) for n in names}
        for ai,a in enumerate(names):
            for b in names[ai:]:evaluate(a,ids[a],b,ids[b],None)
    return dict(status=saved['status'],self_predicates=sum(map(len,saved['selfcases'].values())),cross_predicates=len(saved['checks']))

perms=json.loads((R/'experiments/source_word_traces/result.json').read_text())['calibration']['permutations']
cal=r['calibration'];assert len({tuple(v) for v in cal['initials'].values()})==9
assert sha(canonical([cal['initials'],perms]))==cal['key_sha256']
for n,out in cal['raw'].items():
    plain=cal['pool']['plant_'+n];positions=[cal['initials'][n].index(c) for c in range(83)];got=[]
    for ch in plain:
        inv=[perms[ch].index(i) for i in range(83)];positions=[inv[p] for p in positions];got.append(positions.index(0))
    assert got==out
calibration=inspect(cal['pool'],cal['raw'],cal['result'],{n:['plant_'+n,0] for n in cal['raw']})
assert rules([1,0,1,0],[1,0,1,0],True)==[]
assert (1,2,2) in rules([1,0,1,2],[1,0,1,2],True)
for tiny in r['tiny']:
    rng=random.Random(tiny['seed']);rels={}
    for a,b in itertools.combinations('ABC',2):rels[a,b]={(x,y):bool(rng.randrange(2)) for x in range(3) for y in range(3)}
    exists=any(all(rels[a,b][assignment['ABC'.index(a)],assignment['ABC'.index(b)]] for a,b in itertools.combinations('ABC',2)) for assignment in itertools.product(range(3),repeat=3))
    assert exists==tiny['exists'] and exists==(tiny['result']['witness'] is not None)
summary=[]
for case in r['cases']:
    pool={f:normalized(text,case['profile']) for f,text in fields.items()}
    assert sha(canonical(pool))==case['pool_sha256']
    raw={n:row[1:] for n,row in (rows if case['name']=='actual' else control).items()}
    audited=inspect(pool,raw,case['result']);summary.append(dict(profile=case['profile'],name=case['name'],audit=audited))
    print(case['profile'],case['name'],audited,flush=True)
initial=json.loads((P/'result.initial.json').read_text(encoding='utf-8'));assert len(initial['cases'])==4
for a,b in zip(initial['cases'],r['cases']):
    a=json.loads(json.dumps(a));b=json.loads(json.dumps(b));a['result'].pop('seconds');b['result'].pop('seconds');assert a==b
oldcode=(P/'run.initial.py').read_bytes();newcode=(P/'run.py').read_bytes()
oldline=b"canonical=lambda v:json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()"
newline=b"canonical=lambda v:json.dumps(v,sort_keys=True,separators=(',',':')).encode()"
assert oldcode.replace(oldline,newline)==newcode
receipt=dict(status='PASS',summary=summary,calibration=calibration,tiny_CSPs=32,
             result_sha256=sha((P/'result.json').read_bytes()),checker_sha256=sha(Path(__file__).read_bytes()),
             amendment_hashes={name:sha((P/name).read_bytes()) for name in ['run.initial.py','result.initial.json','AMENDMENT.md']},
             limits='All cached predicates and witnesses audited; SAT search-path/node timing not independently reproduced; relaxation witnesses are not complete permutation keys.')
(P/'check.json').write_text(json.dumps(receipt,indent=2)+'\n')
