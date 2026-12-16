import collections,hashlib,itertools,json,math,random,sys,time
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;R=P.parents[1];sys.path.insert(0,str(R))
from experiments.numeric_middle_deck.run import model
from language import monogram_table,score_segments
from experiments.word_homophony.kernel import objective,run as native
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()
digest=lambda o:hashlib.sha256(canonical(o)).hexdigest()

def lexical(m):
    text=''.join(m['alphabet'][int(c)] for c in m['values'][:7*len(m['values'])//10]);counts=collections.Counter(text.split(' '));assert '' not in counts
    words=sorted(counts);total=sum(counts.values());alpha=total/(sum(len(w)*c for w,c in counts.items())+total);edges=[[-1]*36];terminal=[-math.inf]
    for word in words:
        node=0
        for char in word:
            c=m['alphabet'].index(char)
            if edges[node][c]<0:edges[node][c]=len(edges);edges.append([-1]*36);terminal.append(-math.inf)
            node=edges[node][c]
        terminal[node]=math.log(.9*counts[word]/total)
    proposals=[w for w in words if 1<=len(w)<=12];chars=np.full((len(proposals),12),-1,np.int64)
    for i,w in enumerate(proposals):chars[i,:len(w)]=[m['alphabet'].index(c) for c in w]
    spelling=np.log((1-alpha)*m['unigrams'][:36]/sum(m['unigrams'][:36]))
    return dict(counts=counts,total=total,alpha=alpha,edges=np.array(edges,np.int64),terminal=np.array(terminal),spell_letters=spelling,log_alpha=math.log(alpha),words=proposals,word_chars=chars,word_lengths=np.array(list(map(len,proposals)),np.int64),word_cumulative=np.cumsum([counts[w] for w in proposals],dtype=np.int64))

def scalar(parts,m,l):
    character=score_segments(parts,m);wordscore=0.
    for row in parts:
        for word in ''.join(m['alphabet'][int(c)] for c in row).split(' '):
            fallback=math.log(.1)+l['log_alpha']+sum(l['spell_letters'][m['alphabet'].index(c)] for c in word);known=math.log(.9*l['counts'][word]/l['total']) if word in l['counts'] else -math.inf;peak=max(fallback,known);wordscore+=peak+math.log(math.exp(fallback-peak)+math.exp(known-peak))
    return dict(total=character['total']+wordscore,character=character['total'],lexical=wordscore,chars=character['chars'],per_character=(character['total']+wordscore)/character['chars'])

def flat(parts):
    bounds=np.cumsum([0,*map(len,parts)],dtype=np.int64);return np.array([v for row in parts for v in row],np.int64),bounds

def args(m,l,n):return (m['quad_scores'],monogram_table(n,m['unigrams']),l['edges'],l['terminal'],l['spell_letters'],l['log_alpha'])

def word_change(key,types,text,alphabet):
    assigned={};out=key[:]
    for v,c in zip(types,text):
        letter=alphabet.index(c)
        if v in assigned and assigned[v]!=letter:return None
        assigned[v]=letter;out[v]=letter
    return out

def preflight(m,l):
    rng=random.Random(369000);scores=[];changes=[]
    for i in range(32):
        parts=[[rng.randrange(83) for _ in range(12)] for _ in range(3)];key=[rng.randrange(37) for _ in range(83)];raw,bounds=flat(parts);native_score=objective(np.array(key,np.int64),raw,bounds,*args(m,l,36));python=scalar([[key[v] for v in row] for row in parts],m,l);assert abs(native_score[0]-python['total'])<1e-6 and abs(native_score[1]-python['character'])<1e-6 and abs(native_score[2]-python['lexical'])<1e-6;scores.append(dict(raw=parts,key=key,score=python))
    assert word_change([0]*83,[0,1,2,3],'noon',m['alphabet']) is not None and word_change([0]*83,[0,1,0,1],'noon',m['alphabet']) is None
    for i in range(16):
        types=[rng.randrange(10) for _ in range(5)];text=' '+l['words'][i]+' ';types=(types*10)[:len(text)];key=[rng.randrange(37) for _ in range(83)];answer=word_change(key,types,text,m['alphabet']);changes.append(dict(key=key,types=types,text=text,answer=answer))
    return dict(objectives=scores,word_assignments=changes)

def plant(shape,m,index):
    offset=27000+3000*index;at=8*len(m['values'])//10+offset;plain={}
    for n,row in shape.items():plain[n]=m['values'][at:at+len(row)-1].tolist();at+=len(row)-1;assert len(plain[n])==len(row)-1
    freq=collections.Counter(c for row in plain.values() for c in row);groups={c:2 for c in freq};assert sum(groups.values())<=83
    while sum(groups.values())<83:
        c=max(groups,key=lambda c:(freq[c]/(groups[c]+1),-c));groups[c]+=1
    rng=random.Random(369001+index);labels=rng.sample(range(83),83);key=[-1]*83;pools={};at=0
    for c in sorted(groups):
        pools[c]=labels[at:at+groups[c]];at+=groups[c]
        for v in pools[c]:key[v]=c
    raw={}
    for n,row in plain.items():
        out=[rng.randrange(83)]
        for c in row:out.append(rng.choice([v for v in pools[c] if v!=out[-1]]))
        raw[n]=out;assert [key[v] for v in out[1:]]==row
    return dict(seed=369001+index,offset_final20percent=offset,key=key,key_sha256=digest(key),plaintext=plain,raw=raw,prefix_coverage=len({v for row in raw.values() for v in row[1:2*len(row)//3]}))

def fit(name,raw,m,l,seed):
    prefix=[row[1:2*len(row)//3] for row in raw.values()];suffix=[row[2*len(row)//3:] for row in raw.values()];assert sum(map(len,prefix))==679 and sum(map(len,suffix))==348;values,bounds=flat(prefix);a=args(m,l,679);records=[];best=-math.inf;selected=None;start=time.monotonic()
    for i in range(8):
        if time.monotonic()-start>=600:return dict(status='UNKNOWN_SAFETY',runs=records)
        score,key,final,finalkey,stats,trace,trace_scores=native(values,bounds,a[0],a[1],m['unigrams'],*a[2:],l['word_chars'],l['word_lengths'],l['word_cumulative'],seed+i)
        assert abs(score-scalar([[key[v] for v in row] for row in prefix],m,l)['total'])<1e-6
        records.append(dict(seed=seed+i,score=float(score),key=key.tolist(),final_score=float(final),final_key=finalkey.tolist(),stats=stats.tolist(),checkpoint_keys=trace.tolist(),checkpoint_scores=trace_scores.tolist()))
        if score>best:best=float(score);selected=key.copy()
    frozen=dict(key=selected.tolist(),key_sha256=digest(selected.tolist()),score=best,runs=records);(P/(name+'.frozen.json')).write_bytes(canonical(frozen)+b'\n');decoded={n:[int(selected[v]) for v in row[1:]] for n,row in raw.items()}
    return dict(status='HEURISTIC_CANDIDATE',name=name,freeze=frozen,decoded=decoded,texts={n:''.join(m['alphabet'][c] for c in row) for n,row in decoded.items()},train_score=scalar([[selected[v] for v in row] for row in prefix],m,l),reserve_score=scalar([[selected[v] for v in row] for row in suffix],m,l),seconds=time.monotonic()-start)

def main():
    corpus=json.loads((R/'data/corpus.json').read_bytes());shape={n:corpus['full'][n] for n in corpus['names']};assert sum(map(len,shape.values()))==1036;m=model('en');l=lexical(m);fixtures=preflight(m,l);sources=[plant(shape,m,i) for i in range(2)]
    ci=json.loads((R/'experiments/omission_actual/inputs.json').read_bytes());control=dict(zip(corpus['names'],next(x['full'] for x in ci['cases'] if x['name']=='control')));c3=lambda rows:collections.Counter(tuple(row[i:i+3]) for row in rows.values() for i in range(1,2*len(row)//3-2));assert c3(shape)!=c3(control)
    lexical_info=dict(word_counts=dict(l['counts']),word_counts_sha256=digest(l['counts']),alpha=l['alpha'],proposal_words=l['words'],trie_sha256=hashlib.sha256(l['edges'].astype('<i8').tobytes()+l['terminal'].astype('<f8').tobytes()).hexdigest())
    deps=[P/'PLAN.md',P/'kernel.py',P/'run.py',R/'data/corpus.json',R/'experiments/numeric_middle_deck/run.py',R/'experiments/homophonic_language/language.py',R/'experiments/homophonic_language/resources/en.txt',R/'experiments/omission_actual/inputs.json']
    r=dict(hashes={str(p.relative_to(R)).replace('\\','/'):sha(p) for p in deps},model={k:m[k] for k in ('alphabet','source_sha256','normalized_sha256','model_sha256')},lexical=lexical_info,preflight=fixtures,plants=sources,profiles=[])
    def save():(P/'result.json').write_bytes(canonical(r)+b'\n')
    save();gate=True
    for i,source in enumerate(sources):
        name=f'plant{i}';answer=fit(name,source['raw'],m,l,369100+10*i);correct=sum(a==b for n,row in source['raw'].items() for a,b in zip(answer['decoded'][n][2*len(row)//3-1:],source['plaintext'][n][2*len(row)//3-1:])) if answer['status']=='HEURISTIC_CANDIDATE' else None;passed=correct is not None and correct>=314;r['profiles'].append(dict(name=name,fit=answer,reserved_correct=correct,passed=passed));gate&=passed;save();print(name,correct,passed,answer.get('seconds'),flush=True)
    r['gate']=gate
    if gate:
        for name,raw,seed in [('actual',shape,369500),('control',control,369600)]:
            answer=fit(name,raw,m,l,seed);r['profiles'].append(dict(name=name,fit=answer));save();print(name,answer['status'],flush=True)
            if answer['status']=='HEURISTIC_CANDIDATE':
                for n,text in answer['texts'].items():print(n,text,flush=True)
    else:print('ACTUAL_CONTROL_UNRUN_GATE',flush=True)
    r['terminal']=True;save()

if __name__=='__main__':main()
