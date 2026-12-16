import collections,hashlib,json,math,random,sys,time
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;R=P.parents[1];sys.path.insert(0,str(R))
from eyes import parse_transcription
from experiments.word_homophony import run as base
from experiments.orientation_words.kernel import objective,run as native
from experiments.orientation_words import control as null
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()
digest=lambda o:hashlib.sha256(canonical(o)).hexdigest()

def encode_types(rows):return {n:[2*c+(t%2) for t,c in enumerate(row)] for n,row in rows.items()}

def preflight(shape,m,l):
    parsed,coordinates=parse_transcription();assert parsed==shape
    for n,row in shape.items():
        for t,triple in enumerate(coordinates[n]):
            assert (triple[0][0]==triple[1][0]<triple[2][0]) if t%2==0 else (triple[0][0]==triple[1][0]>triple[2][0])
    old=R/'experiments/word_homophony/kernel.py';assert (P/'kernel.py').read_text()==old.read_text().replace('83','166')
    rng=random.Random(370000);scores=[];changes=[];nulls=[]
    for i in range(32):
        parts=[[rng.randrange(166) for _ in range(12)] for _ in range(3)];key=[rng.randrange(37) for _ in range(166)];raw,bounds=base.flat(parts);measured=objective(np.array(key,np.int64),raw,bounds,*base.args(m,l,36));s=base.scalar([[key[v] for v in row] for row in parts],m,l);assert abs(measured[0]-s['total'])<1e-6 and abs(measured[1]-s['character'])<1e-6 and abs(measured[2]-s['lexical'])<1e-6;scores.append(dict(raw=parts,key=key,score=s))
    for i in range(16):
        text=' '+l['words'][i]+' ';types=[rng.randrange(20) for _ in text];key=[rng.randrange(37) for _ in range(166)];answer=base.word_change(key,types,text,m['alphabet']);changes.append(dict(key=key,types=types,text=text,answer=answer))
        row=[]
        for _ in range(60):row.append(rng.choice([c for c in range(8) if not row or c!=row[-1]]))
        start=i%2;out,proof=null.shuffle(row,start,set(),rng);null.invariants(row,out,start);nulls.append(dict(raw=row,shuffled=out,proof=proof))
    return dict(orientation_cells=1036,objectives=scores,word_assignments=changes,euler=nulls)

def plant(shape,m,index):
    offset=33000+3000*index;at=8*len(m['values'])//10+offset;plain={}
    for n,row in shape.items():plain[n]=m['values'][at:at+len(row)-1].tolist();at+=len(row)-1;assert len(plain[n])==len(row)-1
    rng=random.Random(370001+index);key=[-1]*166;pools={}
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
    return dict(seed=370001+index,offset_final20percent=offset,key=key,key_sha256=digest(key),plaintext=plain,raw=raw,prefix_coverage=len({2*v+i%2 for row in raw.values() for i,v in enumerate(row) if 1<=i<2*len(row)//3}))

def fit(name,raw,m,l,seed):
    types=encode_types(raw);prefix=[row[1:2*len(row)//3] for row in types.values()];suffix=[row[2*len(row)//3:] for row in types.values()];assert sum(map(len,prefix))==679 and sum(map(len,suffix))==348;values,bounds=base.flat(prefix);a=base.args(m,l,679);records=[];best=-math.inf;selected=None;start=time.monotonic()
    for i in range(8):
        if time.monotonic()-start>=600:return dict(status='UNKNOWN_SAFETY',runs=records)
        score,key,final,finalkey,stats,trace,trace_scores=native(values,bounds,a[0],a[1],m['unigrams'],*a[2:],l['word_chars'],l['word_lengths'],l['word_cumulative'],seed+i)
        assert abs(score-base.scalar([[key[v] for v in row] for row in prefix],m,l)['total'])<1e-6
        records.append(dict(seed=seed+i,score=float(score),key=key.tolist(),final_score=float(final),final_key=finalkey.tolist(),stats=stats.tolist(),checkpoint_keys=trace.tolist(),checkpoint_scores=trace_scores.tolist()))
        if score>best:best=float(score);selected=key.copy()
    freeze=dict(key=selected.tolist(),key_sha256=digest(selected.tolist()),score=best,runs=records);(P/(name+'.frozen.json')).write_bytes(canonical(freeze)+b'\n');decoded={n:[int(selected[v]) for v in row[1:]] for n,row in types.items()}
    return dict(status='HEURISTIC_CANDIDATE',name=name,freeze=freeze,decoded=decoded,texts={n:''.join(m['alphabet'][c] for c in row) for n,row in decoded.items()},train_score=base.scalar([[selected[v] for v in row] for row in prefix],m,l),reserve_score=base.scalar([[selected[v] for v in row] for row in suffix],m,l),seconds=time.monotonic()-start)

def main():
    corpus=json.loads((R/'data/corpus.json').read_bytes());shape={n:corpus['full'][n] for n in corpus['names']};assert sum(map(len,shape.values()))==1036;m=base.model('en');l=base.lexical(m);fixtures=preflight(shape,m,l);sources=[plant(shape,m,i) for i in range(2)];control=null.make(shape)
    (P/'control.json').write_bytes(canonical(control)+b'\n');print('control',control['status'],control['attempts'][-1],flush=True)
    old=json.loads((R/'experiments/word_homophony/result.json').read_bytes());lexical=old['lexical'];assert lexical['word_counts']==l['counts'] and lexical['alpha']==l['alpha']
    deps=[P/'PLAN.md',P/'control.py',P/'kernel.py',P/'run.py',P/'control.json',R/'data/corpus.json',R/'eyes.py',R/'data/raw/messages.txt',R/'experiments/word_homophony/run.py',R/'experiments/word_homophony/kernel.py',R/'experiments/word_homophony/result.json',R/'experiments/numeric_middle_deck/run.py',R/'experiments/homophonic_language/language.py',R/'experiments/homophonic_language/resources/en.txt']
    r=dict(hashes={str(p.relative_to(R)).replace('\\','/'):sha(p) for p in deps},model={k:m[k] for k in ('alphabet','source_sha256','normalized_sha256','model_sha256')},lexical=lexical,preflight=fixtures,plants=sources,control_status=control['status'],profiles=[])
    def save():(P/'result.json').write_bytes(canonical(r)+b'\n')
    save();gate=True
    for i,source in enumerate(sources):
        name=f'plant{i}';answer=fit(name,source['raw'],m,l,370100+10*i);correct=sum(a==b for n,row in source['raw'].items() for a,b in zip(answer['decoded'][n][2*len(row)//3-1:],source['plaintext'][n][2*len(row)//3-1:])) if answer['status']=='HEURISTIC_CANDIDATE' else None;passed=correct is not None and correct>=314;r['profiles'].append(dict(name=name,fit=answer,reserved_correct=correct,passed=passed));gate&=passed;save();print(name,correct,passed,answer.get('seconds'),flush=True)
    r['gate']=gate
    if gate and control['status']=='ADMITTED':
        for name,raw,seed in [('actual',shape,370500),('control',control['raw'],370600)]:
            answer=fit(name,raw,m,l,seed);r['profiles'].append(dict(name=name,fit=answer));save();print(name,answer['status'],flush=True)
            if answer['status']=='HEURISTIC_CANDIDATE':
                for n,text in answer['texts'].items():print(n,text,flush=True)
    else:print('ACTUAL_CONTROL_UNRUN_GATE_OR_CONTROL',flush=True)
    r['terminal']=True;save()

if __name__=='__main__':main()
