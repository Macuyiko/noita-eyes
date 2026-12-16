import collections
import gzip
import hashlib
import itertools
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
PAIRS=list(itertools.combinations(range(14),2));RANK={e:i for i,e in enumerate(PAIRS)}
WORDS=[(2,40,2,75,31),(6,58,8,59,32),(6,69,7,72,33),(0,34,1,34,16)]
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n')

def trie(rows):
    children=[{}];paths=[]
    for row in rows:
        v=0;path=[]
        for c in row:
            if c not in children[v]:children[v][c]=len(children);children.append({})
            v=children[v][c];path.append(v)
        paths.append(path)
    return children,paths

def topology(rows,tied):
    children,paths=trie(rows);parent=list(range(len(children)))
    def find(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    if tied:
        for a,u,b,v,n in WORDS:
            for t in range(n):
                x,y=find(paths[a][u-1+t]),find(paths[b][v-1+t]);parent[max(x,y)]=min(x,y)
    roots=sorted({find(v)for path in paths for v in path});index={v:i for i,v in enumerate(roots)}
    mapped=[[index[find(v)]for v in path]for path in paths];neighbors=[set()for _ in roots]
    for branch in children:
        cs=[index[find(v)]for v in branch.values()];assert len(cs)==len(set(cs))
        for c in cs:neighbors[c].update(set(cs)-{c})
    return dict(tied=tied,classes=len(roots),paths=mapped,neighbors=[sorted(x)for x in neighbors],prefix_paths=paths)

def key(g,rep):
    seed=841000000+g*1000+rep;rng=random.Random(seed);edges=list(itertools.combinations(range(1,14),2))
    if g==0:
        center=rng.randrange(1,14);base=[e for e in edges if center in e]
    elif g==1:
        order=rng.sample(range(1,14),13);base=[tuple(sorted((a,b)))for a,b in zip(order,order[1:])]
    else:base=[]
    selected=rng.sample(edges,37)if g==2 else base+rng.sample([e for e in edges if e not in base],25)
    rng.shuffle(selected);mask=rng.getrandbits(37)
    return dict(graph=g,rep=rep,seed=seed,selectors=selected,random_mask=mask,active=1+len({v for e in selected for v in e}))

def symbols(top,distribution,seed):
    weights=([1]*37 if distribution==0 else[max(1,round(1000/(i+1)))for i in range(37)]if distribution==1 else[36]+[1]*36)
    rng=random.Random(seed);chosen=[]
    for v in range(top['classes']):
        forbidden={chosen[w]for w in top['neighbors'][v]if w<v};available=[i for i in range(37)if i not in forbidden]
        draw=rng.randrange(sum(weights[i]for i in available));color=None
        for i in available:
            draw-=weights[i]
            if draw<0:color=i;break
        assert color is not None;chosen.append(color)
    return chosen

def encrypt(inputs,selectors,mask,initial=None):
    rows=[]
    for word in inputs:
        deck=list(range(14))if initial is None else initial[:];out=[]
        for symbol in word:
            i,j=selectors[symbol];out.append(RANK[tuple(sorted((deck[i],deck[j])))])
            if mask>>symbol&1:deck[0],deck[j],deck[i]=deck[j],deck[i],deck[0]
            else:deck[0],deck[i],deck[j]=deck[i],deck[j],deck[0]
        rows.append(out)
    return rows

def decode(rows,selectors,mask):
    lookup={tuple(e):i for i,e in enumerate(selectors)};result=[]
    for row in rows:
        deck=list(range(14));word=[]
        for code in row:
            a,b=PAIRS[code];i,j=sorted((deck.index(a),deck.index(b)));assert i>0
            symbol=lookup[i,j];word.append(symbol)
            if mask>>symbol&1:deck[0],deck[j],deck[i]=deck[j],deck[i],deck[0]
            else:deck[0],deck[i],deck[j]=deck[i],deck[j],deck[0]
        result.append(word)
    return result

def metrics(rows):
    lags=[sum(a==b for row in rows for a,b in zip(row,row[g:]))for g in range(1,5)]
    total=0;windows=0
    for row in rows:
        if len(row)<34:continue
        counts=collections.Counter(row[:34]);score=sum(v*(v-1)for v in counts.values());total+=score;windows+=1
        for old,new in zip(row,row[34:]):
            score-=2*(counts[old]-1);counts[old]-=1;score+=2*counts[new];counts[new]+=1;total+=score;windows+=1
    return dict(distinct=len({v for row in rows for v in row}),lags=lags,ic34_numerator_sum=total,
        ic34_window_count=windows,mean_ic34=total/(windows*34*33))

def pattern(row):
    seen={};return[seen.setdefault(c,len(seen))for c in row]

def main():
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    x=json.loads(corpus.read_bytes());raw=[x['full'][n]for n in x['names']];assert sum(map(len,raw))==1036
    rows=[r[1:]for r in raw];actual=metrics(rows);tops=[topology(rows,t)for t in [False,True]];save('topologies.json',tops)
    keys=[key(g,rep)for g in range(3)for rep in range(64)];save('keys.json',keys);cases=[];invariance=[]
    for keyidx,k in enumerate(keys):
        for orient in range(2):
            mask=0 if orient==0 else k['random_mask'];kh=digest(dict(selectors=k['selectors'],mask=mask))
            for distribution in range(3):
                for context,top in enumerate(tops):
                    seed=841100000+k['graph']*1000000+orient*100000+distribution*10000+context*1000+k['rep']
                    colors=symbols(top,distribution,seed);inputs=[[colors[c]for c in path]for path in top['paths']]
                    ct=encrypt(inputs,k['selectors'],mask);assert decode(ct,k['selectors'],mask)==inputs
                    assert trie(ct)[1]==top['prefix_paths']
                    if context:
                        for a,u,b,v,n in WORDS:
                            assert inputs[a][u-1:u-1+n]==inputs[b][v-1:v-1+n]
                            assert pattern(ct[a][u-1:u-1+n])==pattern(ct[b][v-1:v-1+n])
                    m=metrics(ct);assert m['lags'][0]==0
                    carrier=m['distinct']<=83
                    joint=(carrier and m['mean_ic34']<=actual['mean_ic34']+0.002 and
                        all(m['lags'][j]<=actual['lags'][j]+[0,3,3,6][j]for j in range(1,4)))
                    cases.append(dict(key_index=keyidx,orientation=orient,distribution=distribution,context=context,seed=seed,
                        colors=colors,input_hash=digest(inputs),output_hash=digest(ct),key_hash=kh,metrics=m,
                        full_active_eligible=k['active']==14,carrier_screen=carrier,joint_screen=joint))
                    if keyidx==orient==distribution==context==0:
                        for invseed in range(841900,841904):
                            initial=random.Random(invseed).sample(range(14),14);other=encrypt(inputs,k['selectors'],mask,initial)
                            assert metrics(other)==m;invariance.append(dict(seed=invseed,initial=initial,output_hash=digest(other),metrics=m))
        if k['rep']==63:print('COMPLETE graph',k['graph'],'cases',len(cases),flush=True)
    assert len(cases)==2304
    compressed=gzip.compress(json.dumps(cases,separators=(',',':')).encode(),mtime=0);(HERE/'cases.json.gz').write_bytes(compressed)
    summary=[]
    for g,o,d,t in itertools.product(range(3),range(2),range(3),range(2)):
        cell=[c for c in cases if keys[c['key_index']]['graph']==g and c['orientation']==o and c['distribution']==d and c['context']==t]
        assert len(cell)==64
        eligible=[c for c in cell if c['full_active_eligible']]
        summary.append(dict(graph=g,orientation=o,distribution=d,context=t,cases=64,eligible=len(eligible),
            distinct_range=[min(c['metrics']['distinct']for c in cell),max(c['metrics']['distinct']for c in cell)],
            mean_ic_range=[min(c['metrics']['mean_ic34']for c in cell),max(c['metrics']['mean_ic34']for c in cell)],
            eligible_carrier_pass=sum(c['carrier_screen']for c in eligible),eligible_joint_pass=sum(c['joint_screen']for c in eligible)))
    rename=[]
    for seed in range(841950,841954):
        p=random.Random(seed).sample(range(83),83);changed=[[p[v]for v in row]for row in rows]
        assert metrics(changed)==actual;rename.append(dict(seed=seed,output_hash=digest(changed)))
    result=dict(actual_payload=actual,actual_full=metrics(raw),words_raw=WORDS,summary=summary,
        total_cases=len(cases),unique_selector_graphs=len(keys),eligible_cases=sum(c['full_active_eligible']for c in cases),
        eligible_carrier_pass=sum(c['carrier_screen']and c['full_active_eligible']for c in cases),
        eligible_joint_pass=sum(c['joint_screen']and c['full_active_eligible']for c in cases),initial_deck_invariance=invariance,actual_renamings=rename,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in [corpus,HERE/'PLAN.md',HERE/'run.py',HERE/'topologies.json',HERE/'keys.json',HERE/'cases.json.gz']})
    save('result.json',result);print('ACTUAL',actual,flush=True)
    print('ELIGIBLE',result['eligible_cases'],'CARRIER',result['eligible_carrier_pass'],'JOINT',result['eligible_joint_pass'],flush=True)

if __name__=='__main__':main()
