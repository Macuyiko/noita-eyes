import collections,hashlib,json,math,random,sys,time
from pathlib import Path
import numpy as np
H=Path(__file__).resolve().parent;R=H.parent.parent;sys.path.insert(0,str(R))
from experiments.orientation_fivegram import run as base
from experiments.orientation_fivegram.kernel import run as warmup
from experiments.homophone_group_blocks.kernel import group,run as polish
sha=base.sha;canonical=base.canonical;digest=base.digest

def plant(shape,values,index):
    at=8*len(values)//10+45000+3000*index;plain={}
    for n,row in shape.items():plain[n]=values[at:at+len(row)-1];at+=len(row)-1;assert len(plain[n])==len(row)-1
    rng=random.Random(377001+index);key=[None]*166;pools={}
    for phase in (0,1):
        freq=collections.Counter(c for row in plain.values() for i,c in enumerate(row,1) if i%2==phase);alloc={c:2 for c in freq};assert sum(alloc.values())<=83
        while sum(alloc.values())<83:
            c=max(alloc,key=lambda c:(freq[c]/(alloc[c]+1),-c));alloc[c]+=1
        labels=rng.sample(range(83),83);at=0
        for c in sorted(alloc):
            pools[phase,c]=labels[at:at+alloc[c]];at+=alloc[c]
            for v in pools[phase,c]:key[2*v+phase]=c
    raw={}
    for n,row in plain.items():
        out=[rng.randrange(83)]
        for i,c in enumerate(row,1):out.append(rng.choice([v for v in pools[i%2,c] if v!=out[-1]]))
        raw[n]=out;assert [key[2*v+i%2] for i,v in enumerate(out) if i]==row
    return dict(seed=377001+index,offset=45000+3000*index,key=key,key_sha256=digest(key),plaintext=plain,raw=raw)

def preflight(table):
    fixtures=[];rng=random.Random(377000)
    for m in [5,7]:
        rows=[[rng.randrange(10) for _ in range(12)] for _ in range(3)];key=np.array([rng.randrange(27) for _ in range(166)],np.int64);a,b=2,19;variables=np.arange(m,dtype=np.int64)
        for v in variables:key[v]=rng.choice([a,b])
        g,c,aff,s,e=base.layout(rows);value,chosen,mask,scores=group(key.copy(),variables,a,b,g,c,aff,s,table,e)
        for assignment in range(1<<m):
            k=key.copy()
            for bit,v in enumerate(variables):
                if assignment>>bit&1:k[v]=b if k[v]==a else a
            expected=base.scalar([[int(k[v]) for v in row] for row in rows],table)['score'];assert abs(expected-scores[assignment])<1e-7
        assert abs(value-max(scores))<1e-7 and abs(value-base.scalar([[int(chosen[v]) for v in row] for row in rows],table)['score'])<1e-7
        fixtures.append(dict(rows=rows,key=key.tolist(),variables=variables.tolist(),a=a,b=b,scores=scores.tolist(),selected_mask=int(mask),selected_key=chosen.tolist(),score=float(value)))
    return fixtures

def fit(name,raw,table,prob,seed,blockseed):
    encoded=base.lifted(raw);parts=[row[1:2*len(row)//3] for row in encoded.values()];suffix=[row[2*len(row)//3:] for row in encoded.values()];assert sum(map(len,parts))==679 and sum(map(len,suffix))==348
    g,c,a,s,e=base.layout(parts);runs=[];best=-math.inf;selected=None;started=time.monotonic()
    for j in range(8):
        if time.monotonic()-started>=600:return dict(status='UNKNOWN_SAFETY',runs=runs)
        score,key,initial,initialscore,final,finalscore,traces,scores,evals=warmup(g,c,a,s,table,e,prob,seed+j)
        end,blockkeys,blockscores,blockevals,changes=polish(key,g,c,a,s,table,e,blockseed+j)
        assert np.all(blockscores>=score-1e-7) and np.all(np.diff(blockscores)>=-1e-7)
        actual=base.scalar([[int(end[v]) for v in row] for row in parts],table)['score'];assert abs(actual-blockscores[-1])<1e-7
        record=dict(seed=seed+j,block_seed=blockseed+j,warmup=dict(score=float(score),key=key.tolist(),initial=initial.tolist(),initial_score=float(initialscore),final=final.tolist(),final_score=float(finalscore),trace_keys=traces.tolist(),trace_scores=scores.tolist(),evaluations=int(evals)),key=end.tolist(),score=float(actual),block_keys=blockkeys.tolist(),block_scores=blockscores.tolist(),block_evaluations=blockevals.tolist(),block_changes=changes.tolist());runs.append(record)
        if actual>best:best=float(actual);selected=end.copy()
    frozen=dict(key=selected.tolist(),key_sha256=digest(selected.tolist()),score=best,runs=runs,input_sha256=digest(raw));(H/(name+'.frozen.json')).write_bytes(canonical(frozen)+b'\n')
    decoded={n:[int(selected[v]) for v in row[1:]] for n,row in encoded.items()}
    return dict(status='HEURISTIC_CANDIDATE',frozen=frozen,decoded=decoded,texts={n:''.join(base.ABC[c] for c in row) for n,row in decoded.items()},train=base.scalar([[int(selected[v]) for v in row] for row in parts],table),reserve=base.scalar([[int(selected[v]) for v in row] for row in suffix],table),seconds=time.monotonic()-started)

def main():
    corpus=json.loads((R/'data/corpus.json').read_bytes());shape={n:corpus['full'][n] for n in corpus['names']};assert sum(map(len,shape.values()))==1036
    path=R/'experiments/azdecrypt_resource/model.bin';assert sha(path)=='04e19874b16b10829113f84b7cf512653af7a8b2b3e0a5738661d93fa7f213a8';table=np.frombuffer(path.read_bytes(),dtype=np.uint8)
    values,prob,meta=base.language();pre=base.preflight(table);groupfixtures=preflight(table);plants=[plant(shape,values,i) for i in range(2)]
    control=json.loads((R/'experiments/orientation_words/control.json').read_bytes())['raw'];changed=base.control_check(shape,control)
    paths=[H/'PLAN.md',H/'run.py',H/'kernel.py',R/'data/corpus.json',R/'experiments/azdecrypt_resource/model.bin',R/'experiments/homophonic_language/resources/en.txt',R/'experiments/orientation_fivegram/run.py',R/'experiments/orientation_fivegram/kernel.py',R/'experiments/orientation_words/control.json']
    r=dict(hashes={str(p.relative_to(R)).replace('\\','/'):sha(p) for p in paths},source=meta,probabilities=prob.tolist(),warmup_preflight=pre,group_preflight=groupfixtures,plants=plants,control_changed=changed,profiles=[])
    def save():(H/'result.json').write_bytes(canonical(r)+b'\n')
    save();gate=True
    for i,source in enumerate(plants):
        f=fit('plant'+str(i),source['raw'],table,prob,377100+10*i,377200+10*i);entry=dict(name='plant'+str(i),fit=f,passed=False)
        if f['status']=='HEURISTIC_CANDIDATE':
            correct=sum(x==y for n,row in shape.items() for x,y in zip(f['decoded'][n][2*len(row)//3-1:],source['plaintext'][n][2*len(row)//3-1:]));entry.update(reserved_correct=correct,passed=correct>=314)
            key=source['key'];prefix=[row[1:2*len(row)//3] for row in base.lifted(source['raw']).values()];entry['true_train']=base.scalar([[key[v] for v in row] for row in prefix],table)
        r['profiles'].append(entry);gate&=entry['passed'];save();print(entry['name'],entry.get('reserved_correct'),entry['passed'],f.get('seconds'),flush=True)
    r['gate']=gate
    if gate:
        for name,raw,seed,blockseed in [('actual',shape,377500,377700),('control',control,377600,377800)]:
            raw={n:raw[n] for n in corpus['names']};f=fit(name,raw,table,prob,seed,blockseed);r['profiles'].append(dict(name=name,fit=f));save();print(name,f['status'],flush=True)
            if f['status']=='HEURISTIC_CANDIDATE':
                for n,text in f['texts'].items():print(n,text,flush=True)
    else:print('ACTUAL_CONTROL_UNRUN_GATE',flush=True)
    r['terminal']=True;save()

if __name__=='__main__':main()
