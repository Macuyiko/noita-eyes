"""Independent allocated tables, inverse-image memberships and position replay."""
import copy,hashlib,itertools,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
pack=lambda x:json.dumps(x,separators=(',',':')).encode()
digest=lambda x:hashlib.sha256(pack(x)).hexdigest()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

class Schema:
    def __init__(self,n,T,cap):
        self.n=n;self.T=T;self.cap=cap;self.next=1
        def alloc():v=self.next;self.next+=1;return v
        self.p=[[alloc() for _ in range(n)] for _ in range(n)];self.m=[[alloc() for _ in range(n)] for _ in range(T+1)];self.z=[alloc() for _ in range(n)];self.base=self.next-1;self.d={}
        for t in range(T+1):
            for i in range(1,n+1):
                for k in range(1,min(cap+1,i)+1):self.d[t,i,k]=alloc()
        self.variables=self.next-1
    def threshold(self,t,i,k):
        if k==0:return True
        if i<k:return False
        return self.d[t,i,k]

def neg(x):return not x if isinstance(x,bool) else -x
def cleaned(raw):
    if any(type(x) is bool and x for x in raw):return None
    ints=list(dict.fromkeys(x for x in raw if type(x) is not bool))
    if set(ints)&{-x for x in ints}:return None
    return ints

def generate(S,observations):
    n,T,cap=S.n,S.T,S.cap
    for rows in (S.p,list(map(list,zip(*S.p)))):
        for row in rows:
            yield row[:]
            for i in range(n):
                for j in range(i+1,n):yield [-row[i],-row[j]]
    yield S.z[:]
    for i in range(n):
        for j in range(i+1,n):yield [-S.z[i],-S.z[j]]
    for x in range(n):yield [-S.z[x],S.p[x][x]];yield [-S.z[x],-S.m[0][x]]
    for t in range(T):
        for x in range(n):
            for y in range(n):yield [-S.p[x][y],-S.m[t+1][x],S.m[t][y]];yield [-S.p[x][y],S.m[t+1][x],-S.m[t][y]]
    for t in range(T+1):
        for i in range(1,n+1):
            for k in range(1,min(cap+1,i)+1):
                y=S.threshold(t,i,k);a=S.threshold(t,i-1,k);b=S.m[t][i-1];c=S.threshold(t,i-1,k-1)
                for raw in ([neg(a),y],[-b,neg(c),y],[-y,a,b],[-y,a,c]):
                    clause=cleaned(raw)
                    if clause is not None:yield clause
        if cap<n:yield [-S.threshold(t,n,cap+1)]
    for t in range(1,T+1):
        for k in range(1,min(cap,n)+1):yield [-S.threshold(0,n,k),S.threshold(t,n,k)];yield [S.threshold(0,n,k),-S.threshold(t,n,k)]
    for u,t,x in observations:yield [-S.z[u],S.m[t][x]]

def extended(S,primary):
    v=primary[:]+[False]*(S.variables-S.base)
    for t in range(S.T+1):
        count=0
        for i in range(1,S.n+1):
            count+=v[S.m[t][i-1]]
            for k in range(1,min(S.cap+1,i)+1):v[S.d[t,i,k]]=count>=k
    return v

def semantics(S,v,obs):
    selected=[u for u,z in enumerate(S.z) if v[z]]
    if len(selected)!=1:return False
    G=[]
    for row in S.p:
        one=[j for j,p in enumerate(row) if v[p]]
        if len(one)!=1:return False
        G.append(one[0])
    if len(set(G))!=S.n:return False
    u=selected[0];M=[[v[j] for j in row] for row in S.m]
    if G[u]!=u or M[0][u]:return False
    if any(M[t+1]!=[M[t][G[x]] for x in range(S.n)] for t in range(S.T)):return False
    return all(sum(row)<=S.cap and sum(row)==sum(M[0]) for row in M) and all(h!=u or M[t][x] for h,t,x in obs)

def passes(v,cs):return all(any((lit>0)==v[abs(lit)] for lit in c) for c in cs)
def valid_key(u,G,A):assert sorted(G)==list(range(len(G))) and G[u]==u and A==sorted(set(A)) and u not in A and all(0<=x<len(G) for x in A)
def values(S,u,G,A):
    valid_key(u,G,A);v=[False]*(S.base+1)
    for x,y in enumerate(G):v[S.p[x][y]]=True
    v[S.z[u]]=True;active=set(A)
    for t in range(S.T+1):
        for x in active:v[S.m[t][x]]=True
        active={x for x in range(S.n) if G[x] in active}
    return extended(S,v)

def tokens(raw,u,n):
    deck=list(range(n));deck[u],deck[raw[0]]=deck[raw[0]],deck[u];out=[]
    for c in raw[1:]:
        p=deck.index(c);assert p!=u;out.append(p);deck[u],deck[p]=deck[p],deck[u]
    return out

def inspect(S,obs,v):
    h=hashlib.sha256();count=0
    for clause in generate(S,obs):assert any((lit>0)==v[abs(lit)] for lit in clause);h.update(pack(clause)+b'\n');count+=1
    return {'variables':S.variables,'clauses':count,'cnf_sha256':h.hexdigest(),'witness_sha256':digest(v)}

def main():
    r=json.loads((P/'report.json').read_text());assert r['status']=='COMPLETE_N189_ENCODING_VALIDATION_ONLY' and r['native_calls']==r['actual_cnf_calls']==0
    for path,h in r['bindings'].items():assert sha(ROOT/path)==h
    assert r['bindings']['data/corpus.json']=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';obs=[(0,0,1),(1,1,0)];total=0
    for cap,record in enumerate(r['tiny']):
        S=Schema(2,2,cap);C=list(generate(S,obs));receipt=hashlib.sha256();count=0
        for bits in range(1<<S.base):
            v=extended(S,[False]+[bool(bits&(1<<j)) for j in range(S.base)]);a=semantics(S,v,obs);assert passes(v,C)==a;count+=a;receipt.update(pack([bits,a])+b'\n');total+=1
        assert record=={'n':2,'T':2,'cap':cap,'primary_assignments':1<<S.base,'satisfying_primaries':count,'receipt_sha256':receipt.hexdigest(),'cnf_sha256':digest(C),'variables':S.variables,'clauses':len(C)}
    assert len(r['random_tiny'])==64;rng=random.Random(189900)
    for i,item in enumerate(r['random_tiny']):
        S=Schema(3,3,i%4);primary=[False]+[bool(rng.randrange(2)) for _ in range(S.base)];v=extended(S,primary);answer=semantics(S,v,[]);assert item=={'primary':primary,'cap':i%4,'answer':answer,'witness_sha256':digest(v)} and passes(v,generate(S,[]))==answer
    gate=[]
    for a,b,c,y in itertools.product((False,True),repeat=4):
        v=[False,a,b,c,y];truth=passes(v,[[-1,4],[-2,-3,4],[-4,1,2],[-4,1,3]]);assert truth==(y==(a or b and c));gate.append(truth)
    assert gate==r['gate_truth'];rng=random.Random(189901);assert len(r['counters'])==128
    for i,item in enumerate(r['counters']):
        n=1+i%8;cap=i%(n+1);S=Schema(n,0,cap);bits=[bool(rng.randrange(2)) for _ in range(n)];v=[False]*(S.base+1)
        for x,b in enumerate(bits):v[S.m[0][x]]=b
        v=extended(S,v);assert item=={'n':n,'cap':cap,'bits':bits,'witness_sha256':digest(v)} and all(v[var]==(sum(bits[:j])>=k) for (t,j,k),var in S.d.items());assert passes(v,[c for c in generate(S,[]) if any(abs(l)>S.base for l in c)])==(sum(bits)<=cap)
    print('Independent schema PASS',total,64,128,flush=True)
    prev=ROOT/'experiments/iv_arbitrary_reserve';a=json.loads((prev/'audit.json').read_text());assert a['status']=='PASS_IV_ARBITRARY_RESERVE_VALIDATION' and a['report_sha256']==sha(prev/'report.json') and a['checker_sha256']==sha(prev/'check.py');d=json.loads((ROOT/'data/corpus.json').read_text());lengths=[len(d['full'][name]) for name in d['names']];assert r['geometry']=={'n':83,'T':89,'cap':30,'full_cells':1036,'prefix_cells':679,'suffix_not_fit':348};views=[];body=0
    assert len(r['sources'])==2 and len(r['views'])==len(r['receipts'])==4
    for i,p in enumerate(r['sources']):
        rng=random.Random(189001+i);C=list(range(83));rng.shuffle(C);R=list(range(82));rng.shuffle(R);S0=sorted(rng.sample(range(82),30));u=C[0];G=[u if x==u else C[R[C.index(x)-1]+1] for x in range(83)];A=sorted(C[j+1] for j in S0);assert p['seed']==189001+i and p['C']==C and p['R']==R and p['S']==S0 and p['u']==u and p['G']==G and p['A']==A and p['key_sha256']==digest([C,R,S0]) and p['normalized_key_sha256']==digest([u,G,A]);assert list(map(len,p['rows']))==lengths
        for N,raw,selected in zip(lengths,p['rows'],p['selected']):
            h=rng.randrange(83);ss=[rng.choice(S0) for _ in range(N-1)];assert ss==selected;pos={x:j for j,x in enumerate(C)};pos[u],pos[h]=pos[h],0;encoded=[h]
            for s in ss:
                oldtop=next(x for x,p0 in pos.items() if p0==0);newtop=next(x for x,p0 in pos.items() if p0==s+1);encoded.append(newtop);pos[oldtop],pos[newtop]=s+1,0
                for x in pos:
                    if pos[x]>0:pos[x]=1+R[pos[x]-1]
            assert encoded==raw;body+=len(ss)
        views.append({'name':'source'+str(i),'rows':p['rows'],'u':u,'G':G,'A':A});pi=list(range(83));random.Random(189101+i).shuffle(pi);GG=[0]*83
        for x in range(83):GG[pi[x]]=pi[G[x]]
        views.append({'name':'source'+str(i)+'_global','rows':[[pi[x] for x in row] for row in p['rows']],'u':pi[u],'G':GG,'A':sorted(pi[x] for x in A),'pi':pi})
    assert views==r['views'];fullclauses=0
    for view,rec in zip(views,r['receipts']):
        prefixes=[row[:2*len(row)//3] for row in view['rows']];obs=[(u,t,x) for u in range(83) for row in prefixes for t,x in enumerate(tokens(row,u,83))];S=Schema(83,89,30);v=values(S,view['u'],view['G'],view['A']);assert semantics(S,v,obs);expected=inspect(S,obs,v);expected.update(name=view['name'],observation_count=len(obs),observations_sha256=digest(obs),prefixes_sha256=digest(prefixes),normalized_key_sha256=digest([view['u'],view['G'],view['A']]));assert rec==expected and rec['variables']==204162 and rec['clauses']==2605283;fullclauses+=rec['clauses'];print('Full clause check PASS',view['name'],rec['clauses'],flush=True)
    damages=0;view=views[0];S=Schema(83,89,30);v=values(S,view['u'],view['G'],view['A'])
    for kind in range(6):
        try:
            if kind==0:
                G=view['G'][:];G[0]=G[1];valid_key(view['u'],G,view['A'])
            elif kind==1:valid_key(view['u'],view['G'],sorted(view['A']+[view['u']]))
            elif kind==2:
                bad=v[:];bad[S.m[1][0]]^=1;bad=extended(S,bad[:S.base+1]);assert passes(bad,generate(S,[]))
            elif kind==3:
                bad=v[:];bad[S.d[0,1,1]]^=1;assert passes(bad,generate(S,[]))
            elif kind==4:
                bad=copy.deepcopy(r['receipts'][0]);bad['clauses']-=1;assert bad==r['receipts'][0]
            else:
                Q=Schema(2,2,1);cs=list(generate(Q,[(0,0,1),(1,1,0)]));cs[0],cs[1]=cs[1],cs[0];assert digest(cs)==r['tiny'][1]['cnf_sha256']
        except AssertionError:damages+=1
        else:raise AssertionError('ENCODING_DAMAGE_ACCEPTED')
    out={'status':'PASS_IV_MEMBERSHIP_CNF_AUDIT','primary_assignments_exhausted':total,'random_primary_cases':64,'local_gate_truth_rows':16,'counter_input_vectors':128,'full_known_views':4,'full_clauses_checked':fullclauses,'variables_each_full':204162,'clauses_each_full':2605283,'source_physical_body_cells':body,'damage_cases':damages,'native_solver_calls':0,'actual_cnf_calls':0,'report_sha256':sha(P/'report.json'),'checker_sha256':sha(P/'check.py'),'scope':'Encoding/supplied-key validation only; threshold functional uniqueness by local gate truth table and prefix induction, not all auxiliary assignments exhausted. No unknown key recovery, model exclusion or solution.'};(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out),flush=True)
if __name__=='__main__':main()
