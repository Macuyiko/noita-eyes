import collections,hashlib,json,math,random,re,sys,time
from pathlib import Path
import numpy as np
H=Path(__file__).resolve().parent;R=H.parent.parent;sys.path.insert(0,str(R))
from experiments.orientation_fivegram.kernel import run as native,setup,trial
ABC='ABCDEFGHIJKLMNOPQRSTUVWXYZ '
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def canonical(x): return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def digest(x): return hashlib.sha256(canonical(x)).hexdigest()

def language():
    source=R/'experiments/homophonic_language/resources/en.txt';text=source.read_text(encoding='utf-8-sig')
    start=re.search(r'^\*\*\* START OF .*\*\*\*\s*$',text,re.M);end=re.search(r'^\*\*\* END OF .*\*\*\*\s*$',text,re.M)
    text=re.sub(' +',' ',''.join(c if c in ABC[:-1] else ' ' for c in text[start.end():end.start()].upper())).strip()
    values=[ABC.index(c) for c in text];count=np.bincount(values[:7*len(values)//10],minlength=27).astype(float);prob=(count+.5)/(count.sum()+13.5)
    return values,prob,dict(source_sha256=sha(source),normalized_sha256=hashlib.sha256(text.encode()).hexdigest(),length=len(text))

def lifted(raw): return {n:[2*v+i%2 for i,v in enumerate(row)] for n,row in raw.items()}
def layout(parts):
    grams=np.array([row[i:i+5] for row in parts for i in range(len(row)-4)],np.int64)
    counts=np.bincount([v for row in parts for v in row],minlength=166).astype(np.int64)
    affected=np.zeros((166,len(grams)),np.int64);sizes=np.zeros(166,np.int64)
    for v in range(166):
        indices=np.flatnonzero(np.any(grams==v,axis=1));sizes[v]=len(indices);affected[v,:len(indices)]=indices
    n=int(sum(counts));entropy=np.array([0.]+[-(c/n)*math.log2(c/n) for c in range(1,n+1)])
    return grams,counts,affected,sizes,entropy

def scalar(parts,table):
    counts=collections.Counter(c for row in parts for c in row);n=sum(counts.values());h=-sum(c/n*math.log2(c/n) for c in counts.values())
    values=[]
    for row in parts:
        for i in range(len(row)-4):
            a=0
            for c in row[i:i+5]: a=a*27+int(c)
            values.append(int(table[a]))
    return dict(score=sum(values)/len(values)*h,byte_sum=sum(values),windows=len(values),entropy=h)

def plant(shape,values,index):
    at=8*len(values)//10+39000+3000*index;plain={}
    for n,row in shape.items():plain[n]=values[at:at+len(row)-1];at+=len(row)-1;assert len(plain[n])==len(row)-1
    rng=random.Random(375001+index);key=[None]*166;pools={}
    for phase in (0,1):
        freq=collections.Counter(c for row in plain.values() for i,c in enumerate(row,1) if i%2==phase);groups={c:2 for c in freq};assert sum(groups.values())<=83
        while sum(groups.values())<83:
            c=max(groups,key=lambda c:(freq[c]/(groups[c]+1),-c));groups[c]+=1
        labels=rng.sample(range(83),83);a=0
        for c in sorted(groups):
            pools[phase,c]=labels[a:a+groups[c]];a+=groups[c]
            for v in pools[phase,c]:key[2*v+phase]=c
    raw={}
    for n,row in plain.items():
        out=[rng.randrange(83)]
        for i,c in enumerate(row,1):out.append(rng.choice([v for v in pools[i%2,c] if v!=out[-1]]))
        raw[n]=out;assert [key[2*v+i%2] for i,v in enumerate(out) if i]==row
    return dict(seed=375001+index,offset=39000+3000*index,key=key,key_sha256=digest(key),plaintext=plain,raw=raw)

def preflight(table):
    rng=random.Random(375000);fixtures=[];vectors=[]
    for i in range(32):
        rows=[[rng.randrange(166) for _ in range(12)] for _ in range(3)];key=np.array([rng.randrange(27) for _ in range(166)],np.int64)
        g,c,a,s,e=layout(rows);letters,cache,total,h=setup(key,g,c,table,e);actual=scalar([[int(key[v]) for v in row] for row in rows],table)
        assert abs(total/len(g)*h-actual['score'])<1e-8
        fixtures.append(dict(rows=rows,key=key.tolist(),score=actual))
        if i<8:
            v=rows[0][i];scores=[]
            for new in range(27):
                t,hh=trial(key,v,new,c,letters,g,a,s,cache,table,e,total,h);changed=key.copy();changed[v]=new
                literal=scalar([[int(changed[x]) for x in row] for row in rows],table)['score'];assert abs(t/len(g)*hh-literal)<1e-8;scores.append(float(t/len(g)*hh))
            vectors.append(dict(fixture=i,type=v,scores=scores))
    return dict(objectives=fixtures,conditionals=vectors)

def control_check(shape,control):
    def rep(data):
        c=collections.Counter(tuple(row[i:i+4]) for row in data.values() for i in range(len(row)-3));return {k:v for k,v in c.items() if v>1}
    assert rep(shape)==rep(control)
    for n,row in shape.items():
        other=control[n];assert len(row)==len(other) and not any(a==b for a,b in zip(other,other[1:]))
        cut=2*len(row)//3
        for start,end in [(0,len(row)),(0,cut),(cut-1,len(row))]:
            a=[2*v+i%2 for i,v in enumerate(row) if start<=i<end];b=[2*v+i%2 for i,v in enumerate(other) if start<=i<end]
            assert a[:4]==b[:4] and a[-4:]==b[-4:] and collections.Counter(a)==collections.Counter(b) and collections.Counter(zip(a,a[1:]))==collections.Counter(zip(b,b[1:]))
    changed=sum(a!=b for n in shape for a,b in zip(shape[n],control[n]));assert changed>=64
    c5=lambda data:collections.Counter(tuple(row[i:i+5]) for row in lifted(data).values() for i in range(1,2*len(row)//3-4))
    assert c5(shape)!=c5(control);return changed

def fit(name,raw,table,prob,seed):
    encoded=lifted(raw);parts=[row[1:2*len(row)//3] for row in encoded.values()];suffix=[row[2*len(row)//3:] for row in encoded.values()]
    assert sum(map(len,parts))==679 and sum(map(len,suffix))==348
    g,c,a,s,e=layout(parts);runs=[];best=-math.inf;selected=None;started=time.monotonic()
    for j in range(8):
        if time.monotonic()-started>=600:return dict(status='UNKNOWN_SAFETY',runs=runs)
        score,key,initial,initialscore,final,finalscore,traces,scores,evals=native(g,c,a,s,table,e,prob,seed+j)
        assert evals==32*166*27 and abs(score-scalar([[int(key[v]) for v in row] for row in parts],table)['score'])<1e-7
        runs.append(dict(seed=seed+j,score=float(score),key=key.tolist(),initial=initial.tolist(),initial_score=float(initialscore),final=final.tolist(),final_score=float(finalscore),trace_keys=traces.tolist(),trace_scores=scores.tolist(),evaluations=int(evals)))
        if score>best:best=float(score);selected=key.copy()
    frozen=dict(key=selected.tolist(),key_sha256=digest(selected.tolist()),score=best,runs=runs,input_sha256=digest(raw));(H/(name+'.frozen.json')).write_bytes(canonical(frozen)+b'\n')
    decoded={n:[int(selected[v]) for v in row[1:]] for n,row in encoded.items()}
    return dict(status='HEURISTIC_CANDIDATE',frozen=frozen,decoded=decoded,texts={n:''.join(ABC[c] for c in row) for n,row in decoded.items()},train=scalar([[int(selected[v]) for v in row] for row in parts],table),reserve=scalar([[int(selected[v]) for v in row] for row in suffix],table),seconds=time.monotonic()-started)

def main():
    corpus=json.loads((R/'data/corpus.json').read_bytes());shape={n:corpus['full'][n] for n in corpus['names']};assert sum(map(len,shape.values()))==1036
    table=np.frombuffer((R/'experiments/azdecrypt_resource/model.bin').read_bytes(),dtype=np.uint8);assert len(table)==27**5
    assert sha(R/'experiments/azdecrypt_resource/model.bin')=='04e19874b16b10829113f84b7cf512653af7a8b2b3e0a5738661d93fa7f213a8'
    values,prob,meta=language();fixtures=preflight(table);plants=[plant(shape,values,i) for i in range(2)]
    control=json.loads((R/'experiments/orientation_words/control.json').read_bytes())['raw'];changed=control_check(shape,control)
    paths=[H/'PLAN.md',H/'run.py',H/'kernel.py',R/'data/corpus.json',R/'experiments/homophonic_language/resources/en.txt',R/'experiments/azdecrypt_resource/model.bin',R/'experiments/orientation_words/control.json']
    result=dict(hashes={str(p.relative_to(R)).replace('\\','/'):sha(p) for p in paths},source=meta,probabilities=prob.tolist(),preflight=fixtures,control_changed=changed,plants=plants,profiles=[])
    def save():(H/'result.json').write_bytes(canonical(result)+b'\n')
    save();gate=True
    for i,source in enumerate(plants):
        answer=fit('plant'+str(i),source['raw'],table,prob,375100+10*i);entry=dict(name='plant'+str(i),fit=answer,passed=False)
        if answer['status']=='HEURISTIC_CANDIDATE':
            correct=sum(x==y for n,row in shape.items() for x,y in zip(answer['decoded'][n][2*len(row)//3-1:],source['plaintext'][n][2*len(row)//3-1:]));entry.update(reserved_correct=correct,passed=correct>=314)
            key=source['key'];prefix=[row[1:2*len(row)//3] for row in lifted(source['raw']).values()];entry['true_train']=scalar([[key[v] for v in row] for row in prefix],table)
        result['profiles'].append(entry);gate&=entry['passed'];save();print(entry['name'],entry.get('reserved_correct'),entry['passed'],answer.get('seconds'),flush=True)
    result['gate']=gate
    if gate:
        for name,raw,seed in [('actual',shape,375500),('control',control,375600)]:
            # Canonical name order is required even when JSON object keys were sorted.
            raw={n:raw[n] for n in corpus['names']};answer=fit(name,raw,table,prob,seed);result['profiles'].append(dict(name=name,fit=answer));save();print(name,answer['status'],flush=True)
            if answer['status']=='HEURISTIC_CANDIDATE':
                for n,text in answer['texts'].items():print(n,text,flush=True)
    else:print('ACTUAL_CONTROL_UNRUN_GATE',flush=True)
    result['terminal']=True;save()

if __name__=='__main__':main()
