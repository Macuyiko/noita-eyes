import hashlib,itertools,json,random
from pathlib import Path
from encoding import Layout,clauses,extend,witness
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
pack=lambda x:json.dumps(x,separators=(',',':')).encode()
digest=lambda x:hashlib.sha256(pack(x)).hexdigest()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def token(raw,u,n):
    own={x:x for x in range(n) if x!=u};top=u;out=[]
    for j,c in enumerate(raw):
        if j==0:
            if c!=u:own[u]=own.pop(c)
        else:assert c!=top;x=own.pop(c);out.append(x);own[top]=x
        top=c
    return out

def observations(rows,n):return [(u,t,x) for u in range(n) for raw in rows for t,x in enumerate(token(raw,u,n))]

def semantic(L,v,obs):
    n,T,cap=L.n,L.T,L.cap;P0=[[v[L.P(x,y)] for y in range(n)] for x in range(n)];zz=[u for u in range(n) if v[L.Z(u)]]
    if len(zz)!=1 or any(sum(row)!=1 for row in P0) or any(sum(P0[x][y] for x in range(n))!=1 for y in range(n)):return False
    u=zz[0];G=[row.index(True) for row in P0];M=[[v[L.M(t,x)] for x in range(n)] for t in range(T+1)]
    return G[u]==u and not M[0][u] and all(M[t+1][x]==M[t][G[x]] for t in range(T) for x in range(n)) and all(sum(row)<=cap and sum(row)==sum(M[0]) for row in M) and all(not v[L.Z(h)] or M[t][x] for h,t,x in obs)

def satisfies(v,C):return all(any(v[abs(l)]==(l>0) for l in row) for row in C)

def inspect(L,obs,v):
    h=hashlib.sha256();count=0
    for row in clauses(L,obs):assert any(v[abs(l)]==(l>0) for l in row);h.update(pack(row)+b'\n');count+=1
    return {'variables':L.variables,'clauses':count,'cnf_sha256':h.hexdigest(),'witness_sha256':digest(v)}

def source(lengths,seed):
    rng=random.Random(seed);C=list(range(83));rng.shuffle(C);R=list(range(82));rng.shuffle(R);S=sorted(rng.sample(range(82),30));rows=[];selected=[];G=[C[0] if x==C[0] else C[1+R[C.index(x)-1]] for x in range(83)];A=sorted(C[p+1] for p in S)
    for N in lengths:
        h=rng.randrange(83);ss=[rng.choice(S) for _ in range(N-1)];D=C[:];j=D.index(h);D[0],D[j]=D[j],D[0];raw=[h]
        for s in ss:
            raw.append(D[s+1]);D[0],D[s+1]=D[s+1],D[0];old=D[1:]
            for p,q in enumerate(R):D[1+q]=old[p]
        rows.append(raw);selected.append(ss)
    return {'seed':seed,'C':C,'R':R,'S':S,'u':C[0],'G':G,'A':A,'rows':rows,'selected':selected,'key_sha256':digest([C,R,S]),'normalized_key_sha256':digest([C[0],G,A])}

def main():
    assert not (P/'report.json').exists();prev=ROOT/'experiments/iv_arbitrary_reserve';a=json.loads((prev/'audit.json').read_text());assert a['status']=='PASS_IV_ARBITRARY_RESERVE_VALIDATION' and a['report_sha256']==sha(prev/'report.json') and a['checker_sha256']==sha(prev/'check.py')
    d=json.loads((ROOT/'data/corpus.json').read_text());rows=[d['full'][name] for name in d['names']];lengths=list(map(len,rows));assert sum(lengths)==1036 and sha(ROOT/'data/corpus.json')=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';obs=[(0,0,1),(1,1,0)];tiny=[]
    for cap in range(3):
        L=Layout(2,2,cap);C=list(clauses(L,obs));h=hashlib.sha256();valid=0
        for bits in range(1<<L.base):
            primary=[False]+[bool(bits>>j&1) for j in range(L.base)];v=extend(L,primary);answer=semantic(L,v,obs);assert satisfies(v,C)==answer;valid+=answer;h.update(pack([bits,answer])+b'\n')
        tiny.append({'n':2,'T':2,'cap':cap,'primary_assignments':1<<L.base,'satisfying_primaries':valid,'receipt_sha256':h.hexdigest(),'cnf_sha256':digest(C),'variables':L.variables,'clauses':len(C)})
    rng=random.Random(189900);randomtiny=[]
    for i in range(64):
        L=Layout(3,3,i%4);v=extend(L,[False]+[bool(rng.randrange(2)) for _ in range(L.base)]);C=list(clauses(L));answer=semantic(L,v,[]);assert satisfies(v,C)==answer;randomtiny.append({'primary':v[:L.base+1],'cap':i%4,'answer':answer,'witness_sha256':digest(v)})
    gate_truth=[]
    for aa,bb,cc,yy in itertools.product((False,True),repeat=4):
        value=[False,aa,bb,cc,yy];C=[[-1,4],[-2,-3,4],[-4,1,2],[-4,1,3]];answer=satisfies(value,C);assert answer==(yy==(aa or (bb and cc)));gate_truth.append(answer)
    counters=[];rng=random.Random(189901)
    for i in range(128):
        n=1+i%8;cap=i%(n+1);L=Layout(n,0,cap);bits=[bool(rng.randrange(2)) for _ in range(n)];v=[False]*(L.base+1)
        for x,b in enumerate(bits):v[L.M(0,x)]=b
        v=extend(L,v);expected=all(v[L.D(0,j,k)]==(sum(bits[:j])>=k) for j in range(1,n+1) for k in range(1,min(cap+1,j)+1));assert expected;C=[row for row in clauses(L) if any(abs(x)>L.base for x in row)];assert satisfies(v,C)==(sum(bits)<=cap);counters.append({'n':n,'cap':cap,'bits':bits,'witness_sha256':digest(v)})
    print('Preflight schemas PASS',sum(t['primary_assignments'] for t in tiny),64,128,flush=True);sources=[source(lengths,189001),source(lengths,189002)];views=[]
    for i,s in enumerate(sources):
        view={'name':'source'+str(i),'rows':s['rows'],'u':s['u'],'G':s['G'],'A':s['A']};views.append(view);pi=list(range(83));random.Random(189101+i).shuffle(pi);G=[0]*83
        for x in range(83):G[pi[x]]=pi[s['G'][x]]
        views.append({'name':'source'+str(i)+'_global','rows':[[pi[x] for x in row] for row in s['rows']],'u':pi[s['u']],'G':G,'A':sorted(pi[x] for x in s['A']),'pi':pi})
    receipts=[]
    for v in views:
        prefixes=[row[:2*len(row)//3] for row in v['rows']];obs=observations(prefixes,83);T=max(map(len,prefixes))-2;L=Layout(83,T,30);value=witness(L,v['u'],v['G'],v['A']);assert semantic(L,value,obs);receipt=inspect(L,obs,value);receipt.update(name=v['name'],observation_count=len(obs),observations_sha256=digest(obs),prefixes_sha256=digest(prefixes),normalized_key_sha256=digest([v['u'],v['G'],v['A']]));receipts.append(receipt);print(json.dumps(receipt),flush=True)
    out={'status':'COMPLETE_N189_ENCODING_VALIDATION_ONLY','tiny':tiny,'random_tiny':randomtiny,'gate_truth':gate_truth,'counters':counters,'sources':sources,'views':views,'receipts':receipts,'native_calls':0,'actual_cnf_calls':0,'geometry':{'n':83,'T':89,'cap':30,'full_cells':1036,'prefix_cells':679,'suffix_not_fit':348},'bindings':{str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in (ROOT/'data/corpus.json',prev/'audit.json',prev/'report.json',P/'PROTOCOL.md',P/'encoding.py',P/'run.py')}};(P/'report.json').write_text(json.dumps(out,indent=2)+'\n');print('N189 producer complete',flush=True)
if __name__=='__main__':main()
