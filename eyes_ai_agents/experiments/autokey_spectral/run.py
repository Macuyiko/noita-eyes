from pathlib import Path
import collections,hashlib,json,math,random,re,sys,time,unicodedata
import numpy as np
import numba

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];sys.path.insert(0,str(ROOT))
from experiments.increment_entropy import model
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def canonical(q):
    n=len(q);a=q[0];b=pow((q[1]-a)%n,-1,n)
    return [((v-a)*b)%n for v in q]
def pairs(rows,prefix=True):
    return [(row[i-1],row[i]) for row in rows.values() for i in range(1,2*len(row)//3 if prefix else len(row))]
def histogram(edgepairs,q):return [sum(1 for a,b in edgepairs if (q[b]-q[a])%len(q)==d) for d in range(len(q))]
def entropy(edgepairs,q):return math.fsum(v*math.log(v) for v in histogram(edgepairs,q) if v)

def seeds(matrix):
    n=len(matrix);values,vectors=np.linalg.eig(matrix)
    dc=min(range(n),key=lambda k:abs(values[k]-1))
    indices=sorted((k for k in range(n) if k!=dc),key=lambda k:(-abs(values[k]),float(np.angle(values[k])),k))
    starts=[]
    for k in indices:
        angles=np.angle(vectors[:,k]);order=sorted(range(n),key=lambda i:(float(angles[i]),i))
        q=[0]*n
        for rank,i in enumerate(order):q[i]=rank
        starts.append({'mode':k,'q':canonical(q)})
    return {'eigenvalues_real':values.real.tolist(),'eigenvalues_imag':values.imag.tolist(),
            'eigenvectors_real':vectors.real.tolist(),'eigenvectors_imag':vectors.imag.tolist(),
            'discarded_dc':dc,'starts':starts}

def ideal(n,seed):
    rng=random.Random(seed);q=list(range(n));rng.shuffle(q)
    weights=[0]+[rng.random()+.01 for _ in range(n-1)];total=sum(weights);weights=[v/total for v in weights]
    matrix=np.array([[weights[(q[j]-q[i])%n] for j in range(n)] for i in range(n)])
    out=seeds(matrix);assert all(s['q']==canonical(q) for s in out['starts'])
    return {'n':n,'q':q,'weights':weights,'spectral':out}

def source(lang,index,shape):
    path=ROOT/'experiments/homophonic_language/resources'/f'{lang}.txt';text=path.read_text(encoding='utf-8-sig')
    begin=re.search(r'^\*\*\* START OF .*\*\*\*\s*$',text,re.M);end=re.search(r'^\*\*\* END OF .*\*\*\*\s*$',text,re.M)
    alphabet='abcdefghijklmnopqrstuvwxyz'+('äöå' if lang=='fi' else '')+'0123456789 '
    body=unicodedata.normalize('NFC',text[begin.end():end.start()]).lower()
    body=re.sub(' +',' ',''.join(ch if ch in alphabet[:-1] else ' ' for ch in body)).strip()
    reserved=body[8*len(body)//10:];offset=(len(reserved)-1027)*(index+1)//3;passage=reserved[offset:offset+1027];assert len(passage)==1027
    rng=random.Random(327001+index);q=list(range(83));rng.shuffle(q);inc=rng.sample(range(1,83),len(alphabet));inverse=[q.index(i) for i in range(83)]
    raw={};plain={};at=0
    for name,row in shape.items():
        part=passage[at:at+len(row)-1];at+=len(row)-1;plain[name]=part;x=rng.randrange(83);out=[inverse[x]]
        for ch in part:x=(x+inc[alphabet.index(ch)])%83;out.append(inverse[x])
        raw[name]=out
    assert at==1027 and all(a!=b for row in raw.values() for a,b in zip(row,row[1:]))
    rename=list(range(83));random.Random(327101+index).shuffle(rename);renamed={n:[rename[v] for v in row] for n,row in raw.items()}
    rq=[0]*83
    for c in range(83):rq[rename[c]]=q[c]
    return {'language':lang,'alphabet':alphabet,'source_sha256':sha(path),'normalized_sha256':hashlib.sha256(body.encode()).hexdigest(),
            'offset':offset,'reserved_length':len(reserved),'plaintext':plain,'q':q,'q_sha256':digest(q),'increments':inc,
            'raw':raw,'renaming':rename,'renamed':renamed,'renamed_q':rq}

def arrays(edgepairs):
    counter=collections.Counter(edgepairs);edges=sorted(counter);n=83
    a=np.array([x for x,y in edges],dtype=np.int64);b=np.array([y for x,y in edges],dtype=np.int64);w=np.array([counter[e] for e in edges],dtype=np.int64)
    lists=[[i for i,(x,y) in enumerate(edges) if c in (x,y)] for c in range(n)]
    incident=np.full((n,max(map(len,lists))),-1,dtype=np.int64);sizes=np.array(list(map(len,lists)),dtype=np.int64)
    for c,es in enumerate(lists):incident[c,:len(es)]=es
    return (a,b,w,incident,sizes,model.tables(len(edgepairs)))

def refine(edgepairs,starts,seed):
    ranked=[{**s,'score':entropy(edgepairs,s['q'])} for s in starts]
    selected=sorted(range(len(ranked)),key=lambda i:(-ranked[i]['score'],i))[:8]
    data=arrays(edgepairs);runs=[];began=time.monotonic()
    for j,index in enumerate(selected):
        if time.monotonic()-began>=600:return {'status':'UNKNOWN_TIMEOUT','starts':ranked,'selected_starts':selected,'restarts':runs}
        rs=seed+1000*j;a,b,u=model.schedule(83,250000,rs)
        out=model.kernel(np.array(ranked[index]['q'],dtype=np.int64),*data,a,b,u)
        q,value,accepted,proposed,final,finalvalue=out[:6]
        runs.append({'start_index':index,'seed':rs,'q':q.tolist(),'score':float(value),'accepted':int(accepted),'proposals':int(proposed),
                     'final_q':final.tolist(),'final_score':float(finalvalue),
                     'schedule_sha256':hashlib.sha256(a.astype('<i8').tobytes()+b.astype('<i8').tobytes()+u.astype('<f8').tobytes()).hexdigest()})
    winner=max(range(8),key=lambda j:runs[j]['score'])
    return {'status':'HEURISTIC_CANDIDATE','starts':ranked,'selected_starts':selected,'restarts':runs,'winner':winner,'q':runs[winner]['q'],'score':runs[winner]['score']}

def fit_case(raw,seed):
    ep=pairs(raw);assert len(ep)==679 and all(a!=b for a,b in ep)
    counts=np.zeros((83,83))
    for a,b in ep:counts[a,b]+=1
    matrix=counts.copy()
    for i in range(83):matrix[i]=counts[i]/sum(counts[i]) if sum(counts[i]) else np.ones(83)/83
    spectral=seeds(matrix)
    random_starts=[{'mode':None,'q':model.starting(83,seed+200000+i)} for i in range(82)]
    # Neither arm receives truth/plaintext/reserve.
    return {'matrix':matrix.tolist(),'spectral_decomposition':spectral,
            'spectral_fit':refine(ep,spectral['starts'],seed),
            'random_fit':refine(ep,random_starts,seed+100000)}

def main():
    ideals=[ideal(n,327000+n) for n in (5,7,11,83)]
    cp=ROOT/'data/corpus.json';shape=json.loads(cp.read_text(encoding='utf-8'))['full'];assert sum(map(len,shape.values()))==1036
    fixtures=[source(lang,i,shape) for i,lang in enumerate(('en','fi'))]
    deps=[cp,HERE/'PLAN.md',Path(__file__),ROOT/'experiments/increment_entropy/model.py']
    report={'hashes':{str(p.relative_to(ROOT)):sha(p) for p in deps},'ideal_preflight':ideals,'fixtures':fixtures,'pairs':[],
            'versions':{'numpy':np.__version__,'numba':numba.__version__},'terminal':False,'actual_fits':0}
    def save():(HERE/'result.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    save()
    for i,f in enumerate(fixtures):
        entry={'language':f['language'],'cases':[]};report['pairs'].append(entry)
        # Both arm results for both equivalent cases frozen BEFORE truth check.
        for j,key in enumerate(('raw','renamed')):
            out=fit_case(f[key],327201+10000*i+100*j);entry['cases'].append({'view':key,'result':out});save();print(f['language'],key,'FROZEN',flush=True)
        passed=True
        for c in entry['cases']:
            truth=canonical(f['q'] if c['view']=='raw' else f['renamed_q'])
            for arm in ('spectral_fit','random_fit'):
                fit=c['result'][arm]
                fit['exact_q_matches']=sum(a==b for a,b in zip(fit.get('q',[]),truth))
                fit['true_train_score']=entropy(pairs(f[c['view']]),truth)
                print(f['language'],c['view'],arm,fit['exact_q_matches'],'of83',flush=True)
            passed &= c['result']['spectral_fit']['status']=='HEURISTIC_CANDIDATE' and c['result']['spectral_fit']['exact_q_matches']==83
        entry['passed']=bool(passed);save()
        if not passed:break
    report['all_four_exact_gate']=len(report['pairs'])==2 and all(p['passed'] for p in report['pairs'])
    report['terminal']=True;save()

if __name__=='__main__':main()
