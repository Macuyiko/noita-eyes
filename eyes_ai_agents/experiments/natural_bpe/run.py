import collections,hashlib,json,math,random,re,sys,time
from pathlib import Path
import numpy as np
H=Path(__file__).resolve().parent;ROOT=H.parent.parent;sys.path.insert(0,str(ROOT))
from experiments.natural_bpe.kernel import objective,delta,value,run as native
ABC='ABCDEFGHIJKLMNOPQRSTUVWXYZ '
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def digest(x):return hashlib.sha256(canonical(x)).hexdigest()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def merge(row,a,b,c):
    out=[];i=0
    while i<len(row):
        if i+1<len(row) and row[i]==a and row[i+1]==b:out.append(c);i+=2
        else:out.append(int(row[i]));i+=1
    return out
def encode(row,rules):
    for a,b,c in rules:row=merge(row,a,b,c)
    return list(row)
def language():
    path=ROOT/'experiments/homophonic_language/resources/en.txt';s=path.read_text(encoding='utf-8-sig');a=re.search(r'^\*\*\* START OF .*\*\*\*\s*$',s,re.M).end();b=re.search(r'^\*\*\* END OF .*\*\*\*\s*$',s,re.M).start()
    s=re.sub(' +',' ',''.join(c if c in ABC[:-1] else ' ' for c in s[a:b].upper())).strip()
    return [ABC.index(c) for c in s],dict(source_sha256=sha(path),normalized_sha256=hashlib.sha256(s.encode()).hexdigest(),characters=len(s))
def train(values):
    row=np.array(values[:7*len(values)//10],np.int64);rules=[];trace=[];words=list(ABC)
    for new in range(27,83):
        counts=np.bincount(row[:-1]*83+row[1:],minlength=83**2);pair=int(np.argmax(counts));a,b=divmod(pair,83);assert counts[pair]>0
        rules.append([a,b,new]);trace.append(dict(pair=[a,b],new=new,count=int(counts[pair])));row=np.array(merge(row,a,b,new),np.int64);words.append(words[a]+words[b])
    forbidden=np.zeros((83,83),np.uint8)
    for a,b,_ in rules:forbidden[a,b]=1
    assert not any(forbidden[a,b] for a,b in zip(row,row[1:]))
    c1=np.bincount(row,minlength=83).astype(float);c2=np.bincount(row[:-1]*83+row[1:],minlength=83**2).reshape(83,83);c3=np.bincount((row[:-2]*83+row[1:-1])*83+row[2:],minlength=83**3).reshape(83,83,83)
    p1=(c1+.5)/(len(row)+41.5);p2=(c2+20*p1[None,:])/(c2.sum(axis=1)[:,None]+20);p3=(c3+20*p2[None,:,:])/(c3.sum(axis=2)[:,:,None]+20)
    lp1,lp2,lp3=np.log(p1),np.log(p2),np.log(p3)
    info=dict(rules=rules,trace=trace,words=words,training_tokens=len(row),training_tokens_sha256=hashlib.sha256(row.astype('<i8').tobytes()).hexdigest(),unigrams=p1.tolist(),table_sha256=hashlib.sha256(lp1.astype('<f8').tobytes()+lp2.astype('<f8').tobytes()+lp3.astype('<f8').tobytes()+forbidden.tobytes()).hexdigest())
    return info,(lp1,lp2,lp3,forbidden)
def is_canonical(rows,words,rules):
    return all(encode([ABC.index(c) for v in row for c in words[v]],rules)==list(row) for row in rows)
def layout(rows):
    factors=np.array([[row[i-2] if i>=2 else -1,row[i-1] if i>=1 else -1,v] for row in rows for i,v in enumerate(row)],np.int64);affected=np.zeros((83,len(factors)),np.int64);sizes=np.zeros(83,np.int64)
    for v in range(83):
        ids=np.flatnonzero(np.any(factors==v,axis=1));sizes[v]=len(ids);affected[v,:len(ids)]=ids
    return factors,affected,sizes
def scalar(rows,tables):
    p1,p2,p3,f=tables;total=0.;bad=0
    for row in rows:
        for i,c in enumerate(row):
            total+=float(p1[c] if i==0 else p2[row[i-1],c] if i==1 else p3[row[i-2],row[i-1],c])
            if i and f[row[i-1],c]:bad+=1
    return dict(score=total-20*bad,log_likelihood=total,violations=bad,tokens=sum(map(len,rows)))
def preflight(tables):
    rng=random.Random(382000);scores=[];swaps=[]
    for i in range(32):
        rows=[[rng.randrange(83) for _ in range(12)] for _ in range(3)];key=np.array(rng.sample(range(83),83),np.int64);g,aff,s=layout(rows);v,b=objective(key,g,*tables);expected=scalar([[int(key[x]) for x in row] for row in rows],tables);assert abs(v-expected['score'])<1e-7 and b==expected['violations'];scores.append(dict(rows=rows,key=key.tolist(),score=expected))
        if i<16:
            a,c=rng.sample(range(83),2);cache=np.array([value(key,x,*tables)[0] for x in g]);badcache=np.array([value(key,x,*tables)[1] for x in g],np.int64);trial=key.copy();ds,db,_=delta(trial,a,c,g,aff,s,cache,badcache,*tables);after=scalar([[int(trial[x]) for x in row] for row in rows],tables);assert abs(ds-after['score']+expected['score'])<1e-7 and db==after['violations']-b;swaps.append(dict(fixture=i,a=a,b=c,delta=float(ds),bad_delta=int(db)))
    return dict(objectives=scores,swaps=swaps)
def plant(shape,heldout,index):
    at=10000+4000*index;plain={}
    for n,row in shape.items():plain[n]=heldout[at:at+len(row)-1];at+=len(row)-1;assert len(plain[n])==len(row)-1
    rng=random.Random(382001+index);key=rng.sample(range(83),83);inverse={c:v for v,c in enumerate(key)};raw={n:[rng.randrange(83)]+[inverse[c] for c in plain[n]] for n in shape}
    return dict(seed=382001+index,token_offset=10000+4000*index,key=key,key_sha256=digest(key),plaintext=plain,raw=raw,prefix_coverage=len({v for row in raw.values() for v in row[1:2*len(row)//3]}))
def fit(name,raw,model,tables,seed):
    rows=[row[1:2*len(row)//3] for row in raw.values()];assert sum(map(len,rows))==679;g,aff,s=layout(rows);counts=collections.Counter(v for row in rows for v in row);raw_order=sorted(range(83),key=lambda v:(-counts[v],v));token_order=sorted(range(83),key=lambda v:(-model['unigrams'][v],v));freq=[None]*83
    for a,b in zip(raw_order,token_order):freq[a]=b
    runs=[];candidates=[];start=time.monotonic()
    for j in range(8):
        if time.monotonic()-start>=600:return dict(status='UNKNOWN_SAFETY',runs=runs)
        initial=freq[:] if j==0 else random.Random(seed+j).sample(range(83),83)
        found,best,bestkey,final,finalscore,finalbad,initialscore,initialbad,keys,scores,bads,accepted,evaluated=native(np.array(initial,np.int64),g,aff,s,*tables,seed+j)
        record=dict(seed=seed+j,initial=initial,initial_score=float(initialscore),initial_bad=int(initialbad),best=bestkey.tolist() if found else None,best_score=float(best) if found else None,final=final.tolist(),final_score=float(finalscore),final_bad=int(finalbad),checkpoint_keys=keys.tolist(),checkpoint_scores=scores.tolist(),checkpoint_bad=bads.tolist(),accepted=int(accepted),evaluated=int(evaluated));runs.append(record)
        retained=[('initial',initial,float(initialscore))]
        if found:retained.append(('best',bestkey.tolist(),float(best)))
        retained+=[('final',final.tolist(),float(finalscore))]+[(f'checkpoint{k}',v,float(scores[k])) for k,v in enumerate(keys.tolist())]
        for label,key,score in retained:
            decoded=[[key[v] for v in row] for row in rows];ok=is_canonical(decoded,model['words'],model['rules']);candidates.append(dict(run=j,kind=label,key=key,score=score,canonical=ok))
    valid=[c for c in candidates if c['canonical']]
    if not valid:return dict(status='UNKNOWN_NO_CANONICAL',runs=runs,candidates=candidates,seconds=time.monotonic()-start)
    selected=max(valid,key=lambda c:c['score']);key=selected['key'];frozen=dict(key=key,key_sha256=digest(key),score=selected['score'],selected_run=selected['run'],selected_kind=selected['kind'],runs=runs,candidates=candidates,input_sha256=digest(raw));(H/(name+'.frozen.json')).write_bytes(canonical(frozen)+b'\n')
    decoded={n:[key[v] for v in row[1:]] for n,row in raw.items()};suffix=[[key[v] for v in row[2*len(row)//3:]] for row in raw.values()]
    return dict(status='HEURISTIC_CANDIDATE',frozen=frozen,decoded=decoded,texts={n:''.join(model['words'][v] for v in row) for n,row in decoded.items()},full_canonical=is_canonical(list(decoded.values()),model['words'],model['rules']),train=scalar([[key[v] for v in row] for row in rows],tables),reserve=scalar(suffix,tables),seconds=time.monotonic()-start)
def main():
    corpus=json.loads((ROOT/'data/corpus.json').read_bytes());shape={n:corpus['full'][n] for n in corpus['names']};assert sum(map(len,shape.values()))==1036
    values,source=language();model,tables=train(values);(H/'grammar.json').write_bytes(canonical(model)+b'\n')
    paths=[H/'PLAN.md',H/'run.py',H/'kernel.py',H/'grammar.json',ROOT/'data/corpus.json',ROOT/'experiments/homophonic_language/resources/en.txt',ROOT/'experiments/orientation_words/control.json']
    result=dict(hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in paths},source=source,model=model,profiles=[])
    def save():(H/'result.json').write_bytes(canonical(result)+b'\n')
    dictionary_ok=all(encode([ABC.index(c) for c in word],model['rules'])==[i] for i,word in enumerate(model['words']));result['dictionary_canonical']=dictionary_ok
    if not dictionary_ok:result.update(gate=False,terminal=True,prerequisite_failure='DICTIONARY_CANONICALITY');save();print('PREREQUISITE_FAIL_DICT',flush=True);return
    heldout=encode(values[8*len(values)//10:],model['rules']);plants=[plant(shape,heldout,i) for i in range(2)];result.update(plants=plants,preflight=preflight(tables))
    source_gate=all(is_canonical(list(p['plaintext'].values()),model['words'],model['rules']) for p in plants);result['source_gate']=source_gate
    if not source_gate:result.update(gate=False,terminal=True,prerequisite_failure='PLANT_CANONICALITY');save();print('PREREQUISITE_FAIL_SOURCE',flush=True);return
    control_data=json.loads((ROOT/'experiments/orientation_words/control.json').read_bytes());control={n:control_data['raw'][n] for n in corpus['names']}
    for n in shape:
        assert collections.Counter(shape[n])==collections.Counter(control[n]) and collections.Counter(zip(shape[n],shape[n][1:]))==collections.Counter(zip(control[n],control[n][1:]))
    triples=lambda rows:collections.Counter(tuple(row[i:i+3]) for row in rows.values() for i in range(1,2*len(row)//3-2))
    assert triples(shape)!=triples(control);gate=True;save()
    for i,p in enumerate(plants):
        f=fit('plant'+str(i),{n:p['raw'][n] for n in corpus['names']},model,tables,382100+10*i);entry=dict(name='plant'+str(i),fit=f,passed=False)
        if f['status']=='HEURISTIC_CANDIDATE':
            correct=sum(a==b for n,row in shape.items() for a,b in zip(f['decoded'][n][2*len(row)//3-1:],p['plaintext'][n][2*len(row)//3-1:]));entry.update(reserved_correct=correct,passed=correct>=314 and f['full_canonical'])
            entry['true_train']=scalar([p['plaintext'][n][:2*len(shape[n])//3-1] for n in corpus['names']],tables)
        result['profiles'].append(entry);gate&=entry['passed'];save();print(entry['name'],f['status'],entry.get('reserved_correct'),entry['passed'],f.get('seconds'),flush=True)
    result['gate']=gate
    if gate:
        for name,raw,seed in [('actual',shape,382500),('control',control,382600)]:
            f=fit(name,raw,model,tables,seed);result['profiles'].append(dict(name=name,fit=f));save();print(name,f['status'],flush=True)
            if f['status']=='HEURISTIC_CANDIDATE':
                for n,text in f['texts'].items():print(n,text,flush=True)
    else:print('ACTUAL_CONTROL_UNRUN_GATE',flush=True)
    result['terminal']=True;save()

if __name__=='__main__':main()
