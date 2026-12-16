import hashlib,itertools,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
pack=lambda x:json.dumps(x,separators=(',',':')).encode()
digest=lambda x:hashlib.sha256(pack(x)).hexdigest()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def ownership(raw,u,n):
    own={x:x for x in range(n) if x!=u};top=u;out=[]
    for j,c in enumerate(raw):
        if j==0:
            if c!=u:own[u]=own.pop(c)
        else:
            if c==top:raise ValueError('TOP_EQUAL_BODY')
            x=own.pop(c);out.append(x);own[top]=x
        top=c
    return out

def induced(C,R,S):
    n=len(C);G=[None]*n
    for p,x in enumerate(C[1:]):G[x]=C[1+R[p]]
    A=sorted(C[1+s] for s in S)
    return G,A

def physical(C,R,h,selected,extra_iv_update=False):
    D=C[:];j=D.index(h);D[0],D[j]=D[j],D[0];raw=[h]
    def update():
        old=D[1:]
        for p,q in enumerate(R):D[1+q]=old[p]
    if extra_iv_update:update()
    for s in selected:raw.append(D[1+s]);D[0],D[1+s]=D[1+s],D[0];update()
    return raw

def key_replay(raw,u,G,A):
    n=len(G);labels=[x for x in range(n) if x!=u];assert G[u] is None and sorted(G[x] for x in labels)==labels and A==sorted(set(A)) and set(A)<=set(labels)
    C=[u]+labels;R=[labels.index(G[x]) for x in labels];S={labels.index(x) for x in A};state=list(range(n));selected=[];stream=ownership(raw,u,n)
    for x in stream:
        if x==u:raise ValueError('TOP_TOKEN')
        y=state[x];p=labels.index(y);assert p in S;selected.append(p);state=[None if z==u else G[state[z]] for z in range(n)]
    assert physical(C,R,raw[0],selected)==raw
    return stream,selected

def matrix(u,G,A,T):
    labels=[x for x in range(len(G)) if x!=u];state={x:x for x in labels};rows=[]
    for t in range(T+1):
        row=[int(state[x] in A) for x in labels];rows.append(row);assert sum(row)==len(A);state={x:G[state[x]] for x in labels}
    index={x:j for j,x in enumerate(labels)}
    assert all(rows[t+1][j]==rows[t][index[G[x]]] for t in range(T) for j,x in enumerate(labels))
    return rows

def main():
    assert not (P/'report.json').exists();corpus=json.loads((ROOT/'data/corpus.json').read_text());names=corpus['names'];actual=[corpus['full'][n] for n in names];lengths=list(map(len,actual));assert sum(lengths)==1036 and sha(ROOT/'data/corpus.json')=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    rolling=hashlib.sha256();tiny=matrices=0
    for n in range(2,5):
        m=n-1
        for cc in itertools.permutations(range(n)):
            C=list(cc);u=C[0]
            for rr in itertools.permutations(range(m)):
                R=list(rr)
                for bits in range(1<<m):
                    S=[p for p in range(m) if bits>>p&1];G,A=induced(C,R,S);M=matrix(u,G,A,3);matrices+=1
                    for h in range(n):
                        for selected in itertools.product(S,repeat=3):
                            raw=physical(C,R,h,selected);stream,_=key_replay(raw,u,G,A);assert stream==ownership(raw,u,n);rolling.update(pack([C,R,S,h,list(selected),raw,stream,M])+b'\n');tiny+=1
    print('Tiny mechanics complete',tiny,matrices,flush=True);sources=[];body=0
    for i in range(32):
        rng=random.Random(188001+i);C=list(range(83));rng.shuffle(C);R=list(range(82));rng.shuffle(R);S=sorted(rng.sample(range(82),30));G,A=induced(C,R,S);rows=[];selectors=[]
        for N in lengths:
            h=rng.randrange(83);ss=[rng.choice(S) for _ in range(N-1)];raw=physical(C,R,h,ss);stream,canonical=key_replay(raw,C[0],G,A);assert all(C.index(Gpower)-1 in S for Gpower in A);rows.append(raw);selectors.append(ss);body+=len(ss)
        M=matrix(C[0],G,A,max(lengths)-2);pi=list(range(83));random.Random(188101+i).shuffle(pi);gr=[None]*83
        for x in range(83):
            if x!=C[0]:gr[pi[x]]=pi[G[x]]
        ga=sorted(pi[x] for x in A);globalrows=[[pi[x] for x in row] for row in rows]
        for raw in globalrows:key_replay(raw,pi[C[0]],gr,ga);body+=len(raw)-1
        sources.append({'seed':188001+i,'C':C,'R':R,'S':S,'G':G,'A':A,'rows':rows,'selected':selectors,'key_sha256':digest([C,R,S]),'normalized_key_sha256':digest([C[0],G,A]),'matrix_sha256':digest(M),'prefix_token_coverage':len({x for raw in rows for x in ownership(raw[:2*len(raw)//3],C[0],83)}),'pi':pi,'global_normalized_key_sha256':digest([pi[C[0]],gr,ga])})
    heads=[{'head':u,'full_streams_sha256':digest([ownership(row,u,83) for row in actual])} for u in range(83)];out={'status':'COMPLETE_N188_SUPPLIED_KEY_VALIDATION_ONLY','tiny_cases':tiny,'tiny_body_cells':3*tiny,'tiny_membership_matrices':matrices,'tiny_digest':rolling.hexdigest(),'known_original_global_body_cells':body,'sources':sources,'actual_heads':heads,'actual_full_cells':1036,'future_prefix_cells':679,'suffix_not_fit':348,'bindings':{str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in (ROOT/'data/corpus.json',P/'PROTOCOL.md',P/'run.py')}};(P/'report.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k not in ('sources','actual_heads')}),flush=True)
if __name__=='__main__':main()
