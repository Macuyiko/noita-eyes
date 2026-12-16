import collections,hashlib,json,math,random,sys,time
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;R=P.parents[1];sys.path.insert(0,str(R))
from experiments.numeric_middle_deck.run import model
from experiments.homophonic_language.run import anneal,layout
from language import monogram_table,score_segments
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()

def transform(row):
    assert row[0]!=0;previous=row[0];out=[None];bad=[]
    for i,c in enumerate(row[1:],1):
        if c==0:out.append(None);previous=1;continue
        ratio=c*pow(previous,-1,83)%83
        if ratio==1:bad.append(i);out.append(-1)
        else:out.append(ratio-2)
        previous=c
    return out,bad

def segments(rows,derived,part):
    result=[]
    for name,row in rows.items():
        cut=2*len(row)//3;a,b=(1,cut) if part=='train' else (cut,len(row));piece=[]
        for code in derived[name][a:b]:
            if code is None:
                if piece:result.append(np.array(piece,np.int64));piece=[]
            else:piece.append(code)
        if piece:result.append(np.array(piece,np.int64))
    return result

def fit(name,rows,m,seed):
    derived={};bad={}
    for n,row in rows.items():
        values,positions=transform(row);derived[n]=values
        if positions:bad[n]=positions
    if bad:return dict(name=name,status='UNENCODABLE',bad_raw_positions=bad)
    train=segments(rows,derived,'train');grams,counts,affected,sizes=layout(train);mono=monogram_table(sum(map(len,train)),m['unigrams'])
    began=time.monotonic();records=[];best=-math.inf;selected=None
    for restart in range(8):
        if time.monotonic()-began>=600:return dict(name=name,status='UNKNOWN_SAFETY',restarts=records)
        score,key,accepted=anneal(grams,counts,affected,sizes,m['quad_scores'],mono,m['unigrams'],250000,seed+restart)
        scalar=score_segments([key[s] for s in train],m)['total'];assert abs(score-scalar)<1e-6
        records.append(dict(seed=seed+restart,score=scalar,key=key.tolist(),accepted=int(accepted)))
        if score>best:best=score;selected=key.copy()
    frozen=dict(mapping=selected.tolist(),selected_restart=max(range(8),key=lambda i:records[i]['score']),training_score=best)
    freeze=canonical(frozen)+b'\n';(P/(name+'.frozen.json')).write_bytes(freeze)
    # Evaluation is strictly after the first training-selected key is persisted.
    suffix=segments(rows,derived,'suffix');decoded={n:[None if c is None else int(selected[c]) for c in values] for n,values in derived.items()}
    text={n:''.join('\n' if v is None else m['alphabet'][v] for v in values[1:]) for n,values in decoded.items()}
    return dict(name=name,status='HEURISTIC_CANDIDATE',restarts=records,frozen_sha256=sha(freeze),frozen=frozen,decoded=decoded,text=text,
                training_score=score_segments([selected[s] for s in train],m),suffix_score=score_segments([selected[s] for s in suffix],m),
                train_characters=sum(map(len,train)),suffix_characters=sum(map(len,suffix)),seconds=time.monotonic()-began)

def plant(shape,m,index,seed):
    reserved=m['values'][8*len(m['values'])//10:];offset=10000+3000*index;at=offset;plain={}
    for n,row in shape.items():
        plain[n]=reserved[at:at+len(row)-1].tolist();at+=len(row)-1;assert len(plain[n])==len(row)-1
    rng=random.Random(seed);counts=collections.Counter(c for row in plain.values() for c in row);groups={c:2 for c in counts}
    assert sum(groups.values())<=81
    while sum(groups.values())<81:
        c=max(groups,key=lambda c:(counts[c]/(groups[c]+1),-c));groups[c]+=1
    codes=list(range(2,83));rng.shuffle(codes);key=[0]*81;pools={};at=0
    for c in sorted(groups):
        pools[c]=codes[at:at+groups[c]];at+=groups[c]
        for r in pools[c]:key[r-2]=c
    rows={};markers={};space=m['alphabet'].index(' ')
    for n,original in shape.items():
        text=plain[n];marker=None
        if 0 in original:
            choices=[i for i,c in enumerate(text) if c==space];assert choices
            marker=rng.choice(choices);text[marker]=None;markers[n]=marker+1
        previous=rng.randrange(1,83);raw=[previous]
        for c in text:
            if c is None:raw.append(0);previous=1
            else:previous=previous*rng.choice(pools[c])%83;raw.append(previous)
        rows[n]=raw;derived,bad=transform(raw);assert not bad
        assert [None if c is None else key[c] for c in derived[1:]]==text
    return dict(seed=seed,source_offset_in_final20percent=offset,key=key,key_sha256=sha(canonical(key)),rows=rows,plaintext=plain,marker_raw_positions=markers)

def accuracy(fit,source):
    total=correct=0
    for n,row in source['rows'].items():
        cut=2*len(row)//3
        for raw in range(cut,len(row)):
            expected=source['plaintext'][n][raw-1]
            if expected is not None:total+=1;correct+=fit['decoded'][n][raw]==expected
    return dict(correct=correct,total=total,passed=correct>=math.ceil(.9*total))

def main():
    corpuspath=R/'data/corpus.json';corpus=json.loads(corpuspath.read_bytes());shape=corpus['full'];assert sum(map(len,shape.values()))==1036
    preflight=0
    for previous in range(1,83):
        for ratio in range(2,83):
            c=previous*ratio%83;assert c!=previous and c and c*pow(previous,-1,83)%83==ratio;preflight+=1
    assert transform([7,0,2,4])==([None,None,0,0],[])
    assert transform([7,7])[1]==[1] and transform([7,0,1])[1]==[2]
    pi=list(range(83));other=list(range(2,83));random.Random(355201).shuffle(other);pi[2:]=other
    control={n:[pi[c] for c in row] for n,row in shape.items()};models={lang:model(lang) for lang in ('en','fi')}
    result=dict(corpus_sha256=sha(corpuspath.read_bytes()),preflight_roundtrips=preflight,control_permutation=pi,models={},calibration=[],actual=[])
    for lang,m in models.items():
        result['models'][lang]={k:m[k] for k in ('alphabet','source_sha256','normalized_sha256','model_sha256')}
        gate=True
        for index in range(2):
            seed=355001+(lang=='fi')*2+index;source=plant(shape,m,index,seed);name=f'{lang}_plant{index}';answer=fit(name,source['rows'],m,355100+1000*(lang=='fi')+20*index)
            acc=accuracy(answer,source) if answer['status']=='HEURISTIC_CANDIDATE' else dict(passed=False)
            result['calibration'].append(dict(language=lang,index=index,source=source,fit=answer,accuracy=acc));gate=gate and acc['passed'];print(name,answer['status'],acc,flush=True)
        if gate:
            for label,rows in [('actual',shape),('control',control)]:
                answer=fit(lang+'_'+label,rows,m,355300+1000*(lang=='fi')+(label=='control')*20);result['actual'].append(dict(language=lang,input=label,fit=answer));print(lang,label,answer['status'],flush=True)
        else:print(lang,'TARGET/CONTROL_UNRUN_GATE',flush=True)
    result['code_hashes']={p:sha((P/p).read_bytes()) for p in ('PLAN.md','run.py')}
    result['helper_hashes']={p:sha((R/p).read_bytes()) for p in ('experiments/numeric_middle_deck/run.py','experiments/homophonic_language/run.py','experiments/homophonic_language/language.py')}
    (P/'result.json').write_bytes(canonical(result)+b'\n')

if __name__=='__main__':main()
