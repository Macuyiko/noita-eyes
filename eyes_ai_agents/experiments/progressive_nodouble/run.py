import hashlib,itertools,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def inspect(rows,h,prefix):
    count=0;matches=[]
    for name,row in rows.items():
        end=2*len(row)//3 if prefix else len(row)
        for u in range(h,end):
            for t in range(u+1,end):
                if (t-u)%83 not in (1,82):continue
                count+=1
                if row[u]==row[t]:matches.append({'panel':name,'u':u,'t':t,'lag':t-u,'value':row[u]})
    return {'h':h,'scope':'prefix' if prefix else 'full','comparisons':count,'matches':matches,'status':'EXCLUDED_HARD_SUPPORT_GUARANTEE' if matches else 'UNKNOWN_NO_COUNTEREXAMPLE'}
def preflight():
    supports=pairs=physical=0
    for n in (3,5,7):
        for a in range(1,n):
            for mask in range(1,1<<n):
                S=[i for i in range(n) if mask>>i&1];hard=not any((s+a)%n in S for s in S);safe=all(p!=(q+a)%n for p in S for q in S);assert hard==safe;supports+=1
                for p in S:
                    for q in S:
                        for d in (1,n-1,n+1):assert not hard or p!=(q+a*d)%n;pairs+=1
                if n>5 or not hard:continue
                for C in itertools.permutations(range(n)):
                    for beta in range(n):
                        wheel=list(C[beta:]+C[:beta]);nextwheel=wheel[a:]+wheel[:a]
                        for p in S:
                            for q in S:assert wheel[p]!=nextwheel[q];physical+=1
    return {'support_cases':supports,'code_pair_lag_cases':pairs,'physical_adjacent_pairs':physical}
def plant(lengths,seed,K):
    rng=random.Random(seed);a=rng.randrange(1,83);q=list(range(83));rng.shuffle(q);C=[q.index(i) for i in range(83)];beta=[rng.randrange(83) for _ in lengths];slack=83-2*K;bars=sorted(rng.sample(range(slack+K-1),K-1));points=[-1]+bars+[slack+K-1];gaps=[2+points[i+1]-points[i]-1 for i in range(K)];at=rng.randrange(83);T=[]
    for gap in gaps:T.append(at);at=(at+gap)%83
    S=sorted(a*t%83 for t in T);assert len(set(S))==K and all((s+a)%83 not in S for s in S);raw={};codes=[]
    for m,(name,n) in enumerate(lengths.items()):
        plain=[rng.choice(S) for _ in range(n)];codes.append(plain);raw[name]=[C[(p+beta[m]+a*t)%83] for t,p in enumerate(plain)]
    return {'seed':seed,'K':K,'a':a,'q':q,'beta':beta,'S':S,'gaps':gaps,'T':T,'raw':raw,'codes':codes,'key_sha256':digest([a,q,beta,S])}
def main():
    pf=preflight();rows=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,rows.values()))==1036;lengths={k:len(v) for k,v in rows.items()};plants=[plant(lengths,155001+i,26 if i%2==0 else 37) for i in range(16)]
    for p in plants:
        for h in (0,1):
            for prefix in (True,False):assert not inspect(p['raw'],h,prefix)['matches']
    actual=[inspect(rows,h,prefix) for h in (0,1) for prefix in (True,False)];controls=[]
    for i in range(16):
        rename=list(range(83));random.Random(155100+i).shuffle(rename);renamed={name:[rename[v] for v in row] for name,row in rows.items()};cases=[inspect(renamed,h,prefix) for h in (0,1) for prefix in (True,False)]
        for a,c in zip(actual,cases):assert a['comparisons']==c['comparisons'] and c['matches']==[dict(x,value=rename[x['value']]) for x in a['matches']]
        controls.append({'rename':rename,'raw_sha256':digest(renamed),'cases':cases})
    out={'status':'COMPLETE_HARD_NODOUBLE_PROGRESSIVE_PAIR_TEST','corpus_sha256':sha(ROOT/'data/corpus.json'),'actual_cells':1036,'protocol_sha256':sha(P/'PROTOCOL.md'),'producer_sha256':sha(Path(__file__)),'preflight':pf,'plants':plants,'actual':actual,'controls':controls};(P/'report.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'preflight':pf,'actual':actual,'plants':16,'controls':16},indent=2))
if __name__=='__main__':main()
