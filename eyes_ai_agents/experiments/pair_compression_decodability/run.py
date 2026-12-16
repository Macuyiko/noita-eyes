import hashlib
import itertools
import json
import math
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n')
def even(p):return sum(a>b for i,a in enumerate(p)for b in p[i+1:])%2==0

def group_closure(r,edges):
    n=r+1;gens=[]
    for i,j in edges:
        g=list(range(n));g[0],g[i],g[j]=j,0,i;gens.append(g)
    identity=tuple(range(n));known={identity};queue=[identity]
    for perm in queue:
        for g in gens:
            result=tuple(g[v]for v in perm)
            if result not in known:known.add(result);queue.append(result)
    return known

def algebra():
    cases=[];classified=[]
    for r in range(2,7):
        edges=list(itertools.combinations(range(1,r+1),2));covers=0;stars=0
        for mask in range(1<<len(edges)):
            selected=[e for i,e in enumerate(edges)if mask>>i&1];support=set().union(*(set(e)for e in selected))if selected else set()
            adjacent=any(set(a)&set(b)for a,b in itertools.combinations(selected,2))
            disjoint=any(not(set(a)&set(b))for a,b in itertools.combinations(selected,2))
            if not adjacent:assert len(selected)<=r//2
            if r>=4 and not disjoint:
                assert len(selected)<=r-1
                assert any(all(c in e for e in selected)for c in range(1,r+1))or len(support)<=3
            full=len(support)==r;covers+=full
            if full and r>=5 and r%2:
                assert adjacent
                if not disjoint:
                    assert len(selected)==r-1 and any(all(c in e for e in selected)for c in range(1,r+1));stars+=1
            if full and r<=5:
                group=group_closure(r,selected);assert len(group)==math.factorial(r+1)//2 and all(even(g)for g in group)
                cases.append(dict(nonpivot=r,mask=mask,size=len(group),hash=hashlib.sha256(b''.join(bytes(p)for p in sorted(group))).hexdigest()))
        classified.append(dict(nonpivot=r,graphs=1<<len(edges),full_support=covers,odd_full_intersecting_stars=stars))
    return dict(groups=cases,classification=classified)

def complete(partial,n=14):
    deck=[None]*n
    for slot,card in partial.items():deck[slot]=card
    remaining=iter(c for c in range(n)if c not in partial.values())
    for i,c in enumerate(deck):
        if c is None:deck[i]=next(remaining)
    if not even(deck):
        free=[i for i in range(n)if i not in partial];deck[free[-1]],deck[free[-2]]=deck[free[-2]],deck[free[-1]]
    assert even(deck);return deck

def embeddings():
    edges=list(itertools.combinations(range(14),2));checks=[]
    for a,b in itertools.combinations(edges,2):
        common=set(a)&set(b)
        if common:
            c=next(iter(common));u=next(v for v in a if v!=c);v=next(v for v in b if v!=c)
            deck=complete({1:c,2:u,3:v});heads=((1,2),(1,3))
        else:
            deck=complete({1:a[0],4:a[1],2:b[0],3:b[1]});heads=((1,4),(2,3))
        assert tuple(sorted(deck[i]for i in heads[0]))==a and tuple(sorted(deck[i]for i in heads[1]))==b
        checks.append([list(a),list(b),deck])
    return dict(count=len(checks),incident=sum(bool(set(a)&set(b))for a,b,_ in checks),hash=digest(checks))

def emit(word,selectors,chart,entry=None,orientation=0):
    deck=list(range(14))if entry is None else entry[:];out=[]
    for symbol in word:
        i,j=selectors[symbol];out.append(chart[tuple(sorted((deck[i],deck[j])))])
        if orientation>>symbol&1:deck[0],deck[j],deck[i]=deck[j],deck[i],deck[0]
        else:deck[0],deck[i],deck[j]=deck[i],deck[j],deck[0]
    return out,deck

def ambiguity():
    edges=list(itertools.combinations(range(14),2));proper={e:i%83 for i,e in enumerate(edges)};incident=proper.copy();incident[edges[1]]=0
    stars=[(1,j)for j in range(2,14)];extra=[e for e in itertools.combinations(range(1,14),2)if 1 not in e]
    keys={13:stars+extra[:1],37:stars+extra[:25]};charts={'proper':proper,'incident':incident}
    rng=random.Random(840000);found={};tallies={(k,c):0 for k in keys for c in charts};positive=0
    for trial in range(8192):
        history=[rng.randrange(12)for _ in range(64)];_,entry=emit(history,stars,proper)
        assert len({proper[tuple(sorted((entry[1],entry[j])))]for j in range(2,14)})==12;positive+=1
        for k,selectors in keys.items():
            for name,chart in charts.items():
                seen={};collision=None
                for symbol,(i,j)in enumerate(selectors):
                    color=chart[tuple(sorted((entry[i],entry[j])))];prior=seen.get(color)
                    if prior is not None:collision=(prior,symbol,color);break
                    seen[color]=symbol
                if collision is None:continue
                tallies[k,name]+=1
                if (k,name)in found:continue
                a,b,color=collision;left=history+[a];right=history+[b]
                lc=emit(left,selectors,chart)[0];rc=emit(right,selectors,chart)[0]
                assert left!=right and lc==rc
                found[k,name]=dict(input_alphabet=k,chart=name,trial=trial,history=history,entry=entry,
                    final_inputs=[a,b],same_final_output=color,ciphertext=lc,ciphertext_hash=digest(lc))
    assert len(found)==4
    return dict(selectors={str(k):v for k,v in keys.items()},charts={name:[[list(e),c]for e,c in sorted(ch.items())]for name,ch in charts.items()},
        histories=8192,history_length=64,seed=840000,positive_12symbol_states=positive,
        ambiguity_counts={str(k)+':'+c:v for (k,c),v in tallies.items()},witnesses=[found[k]for k in sorted(found)])

def orientation_proofs():
    selectors=[(1,j)for j in range(2,14)];chart={e:i%83 for i,e in enumerate(itertools.combinations(range(14),2))};templates=[]
    for r in range(12):
        t=(r+1)%12;entry=complete({1:0,2+r:1,0:9,2+t:12})
        templates.append(dict(reverse_input=r,next_input=t,entry=entry))
    allcases=[]
    for mask in range(1,4096):
        r=(mask&-mask).bit_length()-1;template=templates[r]
        ct,_=emit([r,template['next_input']],selectors,chart,template['entry'],mask)
        assert ct==[0,0];allcases.append([mask,r,ct])
    return dict(templates=templates,masks=4095,case_hash=digest(allcases))

def main():
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    c=json.loads(corpus.read_bytes());rows=[c['full'][n]for n in c['names']];assert sum(map(len,rows))==1036
    premise=dict(observed_labels=len({v for row in rows for v in row}),minimum_active_cards_for83pairs=14,
        complete_output_alphabet_established=False,common_reset_established=False)
    result=dict(premise=premise,algebra=algebra(),embeddings=embeddings(),ambiguity=ambiguity(),orientations=orientation_proofs(),
        hashes={str(p.relative_to(ROOT)):sha(p)for p in [corpus,HERE/'PLAN.md',HERE/'run.py']})
    save('result.json',result)
    print('GROUP CASES',len(result['algebra']['groups']),'PAIR EMBEDDINGS',result['embeddings']['count'],'AMBIGUITIES',len(result['ambiguity']['witnesses']),'ORIENTATION MASKS',4095,flush=True)

if __name__=='__main__':main()
