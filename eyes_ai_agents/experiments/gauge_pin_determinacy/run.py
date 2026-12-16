import hashlib,itertools,json,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def solve(A,b,p):
    n=len(A[0]);M=[[int(v)%p for v in row]+[int(rhs)%p] for row,rhs in zip(A,b)];pivots=[];row=0
    for col in range(n):
        found=next((j for j in range(row,len(M)) if M[j][col]),None)
        if found is None:continue
        M[row],M[found]=M[found],M[row];inv=pow(M[row][col],-1,p);M[row]=[(x*inv)%p for x in M[row]]
        for j in range(len(M)):
            if j!=row and M[j][col]:
                factor=M[j][col];M[j]=[(x-factor*y)%p for x,y in zip(M[j],M[row])]
        pivots.append(col);row+=1
    if any(not any(r[:-1]) and r[-1] for r in M):return None
    particular=[0]*n
    for i,col in enumerate(pivots):particular[col]=M[i][-1]
    basis=[]
    for free in range(n):
        if free in pivots:continue
        v=[0]*n;v[free]=1
        for i,col in enumerate(pivots):v[col]=-M[i][free]%p
        basis.append(v)
    return dict(particular=particular,basis=basis,pivots=pivots,rref=M)
def evaluate(A,b,p,raw):
    n=len(A[0]);anchor=[1]+[0]*(n-1);s1=solve(A+[anchor],b+[0],p);s2=solve(A+[anchor],b+[7%p],p);assert s1 and s2
    shifted={i:s1['particular'][i] for i in raw if (s2['particular'][i]-s1['particular'][i])%p==7%p}
    two={i:v for i,v in shifted.items() if list(shifted.values()).count(v)==1}
    forced={i:s1['particular'][i] for i in raw if all(v[i]==0 for v in s1['basis'])}
    return dict(first=s1,second=s2,two_solve_pins=two,nullspace_forced=forced)
def main():
    start=time.monotonic();source=ROOT/'experiments/nullhex_sources/iso_relax.py.source.txt';assert sha(source)=='ecbd9ab3b6cab00482a8b949c2f0dceb1ddb72353f87a007ff3af510f9a7a362'
    mainA=[[-1,1,-1]];mainb=[1];maincase=evaluate(mainA,mainb,83,[0,1]);valid=[]
    for x,u in itertools.product(range(83),repeat=2):
        if (x-u)%83==1 and x!=0:valid.append([0,x,u])
    assert len(valid)==82 and maincase['two_solve_pins']=={0:0,1:1} and maincase['nullspace_forced']=={0:0}
    alternatives=[[0,1,0],[0,2,1]];permutations=[]
    for v in alternatives:
        assert v in valid;q=v[:2]+[x for x in range(83) if x not in v[:2]];assert sorted(q)==list(range(83));permutations.append(q)
    rng=random.Random(133001);oracles=[]
    for p in [3,5]:
        for i in range(96):
            truth=[rng.randrange(p) for _ in range(4)];A=[];b=[]
            for _ in range(rng.randrange(4)):
                a,c,u=[rng.randrange(p) for _ in range(3)];row=[a,c,(-a-c)%p,u];A.append(row);b.append(sum(x*y for x,y in zip(row,truth))%p)
            # A vacuous row retains dimension when no source equations occur.
            if not A:A=[[0]*4];b=[0]
            result=evaluate(A,b,p,[0,1,2]);solutions=[list(v) for v in itertools.product(range(p),repeat=4) if v[0]==0 and all(sum(x*y for x,y in zip(row,v))%p==rhs for row,rhs in zip(A,b))];assert solutions
            actual={j:solutions[0][j] for j in range(3) if len({v[j] for v in solutions})==1};assert result['nullspace_forced']==actual
            false=[j for j,v in result['two_solve_pins'].items() if j not in actual or actual[j]!=v]
            oracles.append(dict(p=p,index=i,A=A,b=b,known_assignment=truth,raw_columns=[0,1,2],result=result,solution_count=len(solutions),solution_sha256=digest(solutions),false_two_solve_columns=false))
    report=dict(experiment='N133',status='COUNTEREXAMPLE_TO_TWO_SOLVE_DETERMINACY_RULE',variable_ids=[0,1,83],A=mainA,b=mainb,field=83,result=maincase,main_fixed_reference_assignments_checked=6889,injective_partial_solutions=82,alternative_assignments=alternatives,full_permutation_witnesses=permutations,oracles=oracles,false_pin_systems=sum(bool(o['false_two_solve_columns']) for o in oracles),nullspace_oracles_passed=len(oracles),source_normalized_sha256=sha(source),code_sha256=sha(__file__),protocol_sha256=sha(HERE/'PROTOCOL.md'),seconds=time.monotonic()-start,scope='Logical criterion modeled locally under free-zero canonical solve; external GFSystem/API and actual16pins not executed or classified. No actual Eye fit, model exclusion, key/plaintext/solution.')
    with (HERE/'report.json').open('x') as f:json.dump(report,f,indent=2)
    print(json.dumps({k:v for k,v in report.items() if k not in ['oracles','full_permutation_witnesses']},indent=2))
if __name__=='__main__':main()
