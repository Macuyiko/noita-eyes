from pathlib import Path
import hashlib,itertools,json,random,sys,time,urllib.request

P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
dump=lambda v:json.dumps(v,sort_keys=True,separators=(',',':')).encode()

def flower(words):
    edges=[];parents=[0];ancestry=[None]
    for word in words:
        at=0
        for j,label in enumerate(word):
            if j==len(word)-1:target=0
            else:
                target=len(parents);parents.append(target);ancestry.append([at,label])
            edges.append([at,label,target]);edges.append([target,-label,at]);at=target
    return edges,parents,ancestry

def fold(words):
    edges,parent,ancestry=flower(words)
    if len(parent)>100000:return dict(status='UNKNOWN_VERTEX_BUDGET')
    rank=[0]*len(parent);merges=[];started=time.monotonic()
    def root(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    for passes in range(1,1001):
        if time.monotonic()-started>60:return dict(status='UNKNOWN_TIME')
        seen={};added=0
        for e,(x,label,y) in enumerate(edges):
            a,b=root(x),root(y);key=(a,label)
            if key in seen:
                old=seen[key];c=root(edges[old][2])
                if b!=c:
                    assert root(edges[old][0])==root(x)
                    merges.append([old,e]);added+=1
                    if rank[b]<rank[c]:b,c=c,b
                    parent[c]=b
                    if rank[b]==rank[c]:rank[b]+=1
            else:seen[key]=e
        if not added:break
    else:return dict(status='UNKNOWN_PASS_BUDGET')
    roots=[root(x) for x in range(len(parent))];adj={}
    for x,label,y in edges:
        key=(roots[x],label);assert key not in adj or adj[key]==roots[y];adj[key]=roots[y]
    return dict(status='FOLDED',initial_vertices=len(parent),roots=roots,merges=merges,
                edges=[[a,l,b] for (a,l),b in sorted(adj.items())],root=roots[0],passes=passes,
                vertices=len(set(roots)),seconds=time.monotonic()-started)

def path(graph,word,lookup=None):
    edges={(a,l):b for a,l,b in graph['edges']} if lookup is None else lookup
    at=graph['root'];visited=[at]
    for letter in word:
        if (at,letter) not in edges:return None
        at=edges[at,letter];visited.append(at)
    return visited if at==graph['root'] else None

def encode(plain,raw):
    alphabet=sorted(set(''.join(plain.values())));ids={c:i+1 for i,c in enumerate(alphabet)}
    seeds=[];seen=set()
    for name,text in plain.items():
        assert len(text)==len(raw[name]);last={}
        for t,c in enumerate(raw[name]):
            if c in last:
                s=last[c];word=tuple(ids[ch] for ch in text[s+1:t+1])
                if word not in seen:
                    seen.add(word);seeds.append(dict(panel=name,s=s,t=t,word=list(word)))
            last[c]=t
    return alphabet,seeds

def analyze(plain,raw):
    started=time.monotonic()
    alphabet,seeds=encode(plain,raw);ids={c:i+1 for i,c in enumerate(alphabet)}
    graph=fold([s['word'] for s in seeds]);result=dict(alphabet=alphabet,seeds=seeds,graph=graph)
    if graph['status']!='FOLDED':return result
    lookup={(a,l):b for a,l,b in graph['edges']}
    for seed in seeds:assert path(graph,seed['word'],lookup) is not None
    failure=None
    for name,text in plain.items():
        for s in range(len(text)):
            if time.monotonic()-started>60:
                result['status']='UNKNOWN_QUERY_TIME';return result
            for t in range(s+1,len(text)):
                if raw[name][s]==raw[name][t]:continue
                word=[ids[ch] for ch in text[s+1:t+1]];p=path(graph,word,lookup)
                if p is not None:
                    failure=dict(panel=name,s=s,t=t,word=word,path=p,source_interval=[s+1,t+1],full_raw_endpoints=[s+1,t+1]);break
            if failure:break
        if failure:break
    heads=None
    for a,b in itertools.combinations(range(1,len(alphabet)+1),2):
        p=path(graph,[-a,b],lookup)
        if p is not None:heads=dict(a=a,b=b,word=[-a,b],path=p);break
    result.update(return_failure=failure,distinct_head_failure=heads,
                  status='REJECT_ORDINARY_ASSIGNMENT' if failure else ('REJECT_DISTINCT_HEAD_ASSIGNMENT' if heads else 'NO_FORCED_CONTRADICTION'))
    return result

def act(word,gs):
    x=0
    for label in word:
        g=gs[abs(label)-1];x=g.index(x) if label>0 else g[x]
    return x

def main():
    tiny=0
    for n in [3,4]:
        for gs in itertools.product(list(itertools.permutations(range(n))),repeat=2):
            seeds=[list(w) for k in range(1,4) for w in itertools.product([1,2],repeat=k) if act(w,gs)==0]
            graph=fold(seeds);assert graph['status']=='FOLDED'
            for k in range(1,5):
                for w in itertools.product([1,2,-1,-2],repeat=k):
                    if path(graph,w) is not None:assert act(w,gs)==0
            tiny+=1
    assert tiny==612
    sample=fold([[1,2],[3,4]]);assert path(sample,[1,2,3,4]) is not None and path(sample,[-4,-3,-2,-1]) is not None
    nonnormal=fold([[1,2]]);assert path(nonnormal,[2,1]) is None
    headexample=fold([[1,2],[1,3]]);assert path(headexample,[-2,3]) is not None
    cp=R/'data/corpus.json';full=json.loads(cp.read_text())['full'];assert sum(map(len,full.values()))==1036
    priorp=R/'experiments/book_arbitrary_iv/result.json';prior=json.loads(priorp.read_text(encoding='utf-8'))
    cal=prior['calibration'];calplain={n:cal['pool']['plant_'+n] for n in cal['raw']}
    calibration=analyze(calplain,cal['raw']);assert calibration['status']=='NO_FORCED_CONTRADICTION'
    known=json.loads((R/'experiments/source_word_traces/result.json').read_text())['calibration']['permutations']
    gs=[known[c] for c in calibration['alphabet']]
    edges,parent,ancestry=flower([s['word'] for s in calibration['seeds']]);point=[0]*len(parent)
    for i,relation in enumerate(ancestry):
        if relation is not None:
            previous,label=relation;point[i]=gs[label-1].index(point[previous])
    for x,label,y in edges:
        g=gs[abs(label)-1];assert point[y]==(g.index(point[x]) if label>0 else g[point[x]])
    for old,new in calibration['graph']['merges']:assert point[edges[old][2]]==point[edges[new][2]]
    calibration['known_point_map']=point
    ci=json.loads((R/'experiments/omission_actual/inputs.json').read_text());control=dict(zip(full,next(x['full'] for x in ci['cases'] if x['name']=='control')))
    cases=[]
    for old in prior['cases']:
        plain=old['result']['passages'];raw={n:row[1:] for n,row in (full if old['name']=='actual' else control).items()}
        got=analyze(plain,raw);qkeys=[]
        for i in range(16):
            rng=random.Random(320001+i);q=list(range(83));rng.shuffle(q)
            changed={n:[q[v] for v in row] for n,row in raw.items()}
            assert encode(plain,changed)==encode(plain,raw)
            assert all((changed[n][s]==changed[n][t])==(row[s]==row[t]) for n,row in raw.items() for s in range(len(row)) for t in range(s+1,len(row)))
            qkeys.append(q)
        cases.append(dict(profile=old['profile'],name=old['name'],result=got,renames=qkeys))
        print(old['profile'],old['name'],got.get('status',got['graph']['status']),'vertices',got['graph'].get('vertices'),'return',got.get('return_failure'),'head',got.get('distinct_head_failure'),flush=True)
    paths=[cp,priorp,R/'experiments/source_word_traces/result.json',R/'experiments/omission_actual/inputs.json',P/'PLAN.md',Path(__file__)]
    result=dict(hashes={str(p.relative_to(R)):sha(p) for p in paths},tiny_known_actions=tiny,calibration=calibration,cases=cases,
                references=['https://arxiv.org/abs/math/0202285'],method='Forced partial inverse-automaton folds only; no83point quotient search or normal closure.')
    (P/'result.json').write_text(json.dumps(result,separators=(',',':'),ensure_ascii=False)+'\n',encoding='utf-8')
if __name__=='__main__':main()
