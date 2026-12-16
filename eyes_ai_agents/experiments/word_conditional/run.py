import collections,hashlib,json,math,random,sys,time
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;R=P.parents[1];sys.path.insert(0,str(R))
from experiments.word_homophony import run as base
from experiments.word_conditional.kernel import candidate_scores,run as native
from experiments.orientation_words.kernel import objective
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()
digest=lambda o:hashlib.sha256(canonical(o)).hexdigest()

def plant(shape,m,index):
    offset=33000+3000*index;at=8*len(m['values'])//10+offset;plain={}
    for n,row in shape.items():plain[n]=m['values'][at:at+len(row)-1].tolist();at+=len(row)-1;assert len(plain[n])==len(row)-1
    rng=random.Random(371001+index);key=[-1]*166;pools={}
    for phase in (0,1):
        freq=collections.Counter(c for row in plain.values() for i,c in enumerate(row,1) if i%2==phase);groups={c:2 for c in freq};assert sum(groups.values())<=83
        while sum(groups.values())<83:
            c=max(groups,key=lambda c:(freq[c]/(groups[c]+1),-c));groups[c]+=1
        labels=rng.sample(range(83),83);at=0
        for c in sorted(groups):
            pools[phase,c]=labels[at:at+groups[c]];at+=groups[c]
            for v in pools[phase,c]:key[2*v+phase]=c
    raw={}
    for n,row in plain.items():
        out=[rng.randrange(83)]
        for i,c in enumerate(row,1):out.append(rng.choice([v for v in pools[i%2,c] if v!=out[-1]]))
        raw[n]=out;assert [key[2*v+i%2] for i,v in enumerate(out) if i]==row
    return dict(seed=371001+index,offset_final20percent=offset,key=key,key_sha256=digest(key),plaintext=plain,raw=raw,prefix_coverage=len({2*v+i%2 for row in raw.values() for i,v in enumerate(row) if 1<=i<2*len(row)//3}))

def preflight(m,l,grouped,bounds):
    rng=random.Random(371000);fixtures=[]
    for i in range(2):
        parts=[[0,1,2,3,4,5,6] if i==0 else [0,1,1,0,4,5,6],[7,8,9,10,11,12,13]];key=np.array([rng.randrange(37) for _ in range(166)],np.int64);word=l['word_chars'][grouped[bounds[1]]]
        if i==0:key[:4]=np.array([36,word[0],word[1],36])
        raw,offsets=base.flat(parts);args=base.args(m,l,14);current=objective(key,raw,offsets,*args)[0];scores,best,bestkey,invalid,identical,scored=candidate_scores(key,current,raw,offsets,0,2,*args,l['word_chars'],grouped,bounds)
        assert abs(current-base.scalar([[key[v] for v in row] for row in parts],m,l)['total'])<1e-6;expected=[current];states=[key]
        for wi in grouped[bounds[1]:bounds[2]]:
            text=' '+l['words'][wi]+' ';trial=base.word_change(key.tolist(),parts[0][:4],text,m['alphabet'])
            if trial is None or trial==key.tolist():expected.append(-math.inf)
            else:expected.append(base.scalar([[trial[v] for v in row] for row in parts],m,l)['total']);states.append(np.array(trial))
        assert len(scores)==len(expected) and all((math.isinf(a) and math.isinf(b)) or abs(a-b)<1e-6 for a,b in zip(scores,expected)) and abs(best-max(expected))<1e-6
        fixtures.append(dict(raw=parts,key=key.tolist(),length=2,start=0,scores=[None if math.isinf(v) else float(v) for v in scores],best=float(best),bestkey=bestkey.tolist(),invalid=int(invalid),identical=int(identical),scored=int(scored)))
    return fixtures

def fit(name,raw,m,l,grouped,group_bounds,seed):
    types={n:[2*c+i%2 for i,c in enumerate(row)] for n,row in raw.items()};prefix=[row[1:2*len(row)//3] for row in types.values()];suffix=[row[2*len(row)//3:] for row in types.values()];assert sum(map(len,prefix))==679 and sum(map(len,suffix))==348;values,bounds=base.flat(prefix);a=base.args(m,l,679);runs=[];best=-math.inf;selected=None;start=time.monotonic()
    for i in range(8):
        if time.monotonic()-start>=600:return dict(status='UNKNOWN_SAFETY',runs=runs)
        score,key,final,finalkey,stats,trace,trace_scores=native(values,bounds,a[0],a[1],m['unigrams'],*a[2:],l['word_chars'],grouped,group_bounds,seed+i);assert abs(score-base.scalar([[key[v] for v in row] for row in prefix],m,l)['total'])<1e-6
        runs.append(dict(seed=seed+i,score=float(score),key=key.tolist(),final_score=float(final),final_key=finalkey.tolist(),stats=stats.tolist(),sweep_keys=trace.tolist(),sweep_scores=trace_scores.tolist()))
        if score>best:best=float(score);selected=key.copy()
    freeze=dict(key=selected.tolist(),key_sha256=digest(selected.tolist()),score=best,runs=runs);(P/(name+'.frozen.json')).write_bytes(canonical(freeze)+b'\n');decoded={n:[int(selected[v]) for v in row[1:]] for n,row in types.items()}
    return dict(status='HEURISTIC_CANDIDATE',name=name,freeze=freeze,decoded=decoded,texts={n:''.join(m['alphabet'][c] for c in row) for n,row in decoded.items()},train_score=base.scalar([[selected[v] for v in row] for row in prefix],m,l),reserve_score=base.scalar([[selected[v] for v in row] for row in suffix],m,l),seconds=time.monotonic()-start)

def main():
    corpus=json.loads((R/'data/corpus.json').read_bytes());shape={n:corpus['full'][n] for n in corpus['names']};assert sum(map(len,shape.values()))==1036;m=base.model('en');l=base.lexical(m);grouped=np.array([i for length in range(1,13) for i,w in enumerate(l['words']) if len(w)==length],np.int64);group_bounds=np.cumsum([0,*[sum(len(w)==length for w in l['words']) for length in range(1,13)]],dtype=np.int64);fixtures=preflight(m,l,grouped,group_bounds);sources=[plant(shape,m,i) for i in range(2)]
    controlpath=R/'experiments/orientation_words/control.json';control=json.loads(controlpath.read_bytes());prior=json.loads((controlpath.parent/'check.json').read_bytes());assert control['status']=='ADMITTED' and prior['status']=='PASS' and prior['control_changed_cells']==363 and sha(controlpath.parent/'check.py')==prior['checker_sha256']
    oldresult=json.loads((controlpath.parent/'result.json').read_bytes());assert sha(controlpath)==oldresult['hashes']['experiments/orientation_words/control.json'] and sha(controlpath.parent/'result.json')==prior['result_sha256']
    lexical=json.loads((R/'experiments/word_homophony/result.json').read_bytes())['lexical'];deps=[P/'PLAN.md',P/'kernel.py',P/'run.py',R/'data/corpus.json',R/'experiments/word_homophony/run.py',R/'experiments/word_homophony/kernel.py',R/'experiments/word_homophony/result.json',R/'experiments/orientation_words/kernel.py',controlpath,controlpath.parent/'check.json',controlpath.parent/'check.py',controlpath.parent/'result.json',R/'experiments/numeric_middle_deck/run.py',R/'experiments/homophonic_language/language.py',R/'experiments/homophonic_language/resources/en.txt']
    r=dict(hashes={str(p.relative_to(R)).replace('\\','/'):sha(p) for p in deps},model={k:m[k] for k in ('alphabet','source_sha256','normalized_sha256','model_sha256')},lexical=lexical,grouped=grouped.tolist(),group_bounds=group_bounds.tolist(),preflight=fixtures,plants=sources,profiles=[])
    def save():(P/'result.json').write_bytes(canonical(r)+b'\n')
    save();gate=True
    for i,source in enumerate(sources):
        name=f'plant{i}';answer=fit(name,source['raw'],m,l,grouped,group_bounds,371100+10*i);correct=sum(a==b for n,row in source['raw'].items() for a,b in zip(answer['decoded'][n][2*len(row)//3-1:],source['plaintext'][n][2*len(row)//3-1:])) if answer['status']=='HEURISTIC_CANDIDATE' else None;passed=correct is not None and correct>=314;r['profiles'].append(dict(name=name,fit=answer,reserved_correct=correct,passed=passed));gate&=passed;save();print(name,correct,passed,answer.get('seconds'),flush=True)
    r['gate']=gate
    if gate:
        for name,raw,seed in [('actual',shape,371500),('control',{n:control['raw'][n] for n in corpus['names']},371600)]:
            answer=fit(name,raw,m,l,grouped,group_bounds,seed);r['profiles'].append(dict(name=name,fit=answer));save();print(name,answer['status'],flush=True)
            if answer['status']=='HEURISTIC_CANDIDATE':
                for n,text in answer['texts'].items():print(n,text,flush=True)
    else:print('ACTUAL_CONTROL_UNRUN_GATE',flush=True)
    r['terminal']=True;save()

if __name__=='__main__':main()
