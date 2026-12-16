"""Independent exhaustive affine-space and permutation-witness verification."""
import copy,hashlib,itertools,json,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def satisfy(A,b,v,p):return all(sum(x*y for x,y in zip(row,v))%p==rhs%p for row,rhs in zip(A,b))
def verify_counterexample(report):
    p=report['field'];A,b=report['A'],report['b'];one,two=report['alternative_assignments'];assert p==83 and A==[[-1,1,-1]] and b==[1]
    assert one[0]==two[0]==0 and one[1]!=two[1] and one[0]!=one[1] and two[0]!=two[1] and satisfy(A,b,one,p) and satisfy(A,b,two,p)
    assert {int(k):v for k,v in report['result']['two_solve_pins'].items()}=={0:0,1:1} and one[1]==1 and two[1]!=1
    assert len(report['full_permutation_witnesses'])==2
    for assignment,key in zip([one,two],report['full_permutation_witnesses']):assert sorted(key)==list(range(83)) and key[:2]==assignment[:2]
def main():
    start=time.monotonic();report=json.loads((HERE/'report.json').read_text());assert report['status']=='COUNTEREXAMPLE_TO_TWO_SOLVE_DETERMINACY_RULE' and report['code_sha256']==sha(HERE/'run.py') and report['protocol_sha256']==sha(HERE/'PROTOCOL.md')
    assert report['source_normalized_sha256']==sha(ROOT/'experiments/nullhex_sources/iso_relax.py.source.txt')
    verify_counterexample(report);mainall=[[0,x,u] for x,u in itertools.product(range(83),repeat=2) if satisfy(report['A'],report['b'],[0,x,u],83)];assert len(mainall)==83 and sum(v[1]!=0 for v in mainall)==report['injective_partial_solutions']==82 and report['main_fixed_reference_assignments_checked']==6889
    rawforced={i:mainall[0][i] for i in [0,1] if len({v[i] for v in mainall})==1};assert rawforced=={int(k):v for k,v in report['result']['nullspace_forced'].items()}=={0:0}
    # Check both chosen solves and exact complete nullspace span in main example.
    for gauge,part in [(0,'first'),(7,'second')]:
        result=report['result'][part];base=result['particular'];basis=result['basis'];assert base[0]==gauge and satisfy(report['A'],report['b'],base,83)
        generated={tuple((base[i]+k*basis[0][i])%83 for i in range(3)) for k in range(83)};actual={tuple([gauge,x,u]) for x,u in itertools.product(range(83),repeat=2) if satisfy(report['A'],report['b'],[gauge,x,u],83)};assert generated==actual
    false=0;systems=0;assignments=0;rng=random.Random(133001)
    for p in [3,5]:
        for i in range(96):
            oracle=report['oracles'][systems];assert oracle['p']==p and oracle['index']==i;truth=[rng.randrange(p) for _ in range(4)];A=[];b=[]
            for _ in range(rng.randrange(4)):
                a,c,u=[rng.randrange(p) for _ in range(3)];row=[a,c,(-a-c)%p,u];A.append(row);b.append(sum(x*y for x,y in zip(row,truth))%p)
            if not A:A=[[0]*4];b=[0]
            assert oracle['A']==A and oracle['b']==b and oracle['known_assignment']==truth and satisfy(A,b,truth,p) and all(sum(row[:3])%p==0 for row in A)
            solutions=[list(v) for v in itertools.product(range(p),repeat=4) if v[0]==0 and satisfy(A,b,v,p)];assignments+=p**4;assert solutions and len(solutions)==oracle['solution_count'] and digest(solutions)==oracle['solution_sha256']
            actual={j:solutions[0][j] for j in range(3) if len({v[j] for v in solutions})==1};result=oracle['result'];assert actual=={int(k):v for k,v in result['nullspace_forced'].items()}
            for gauge,which in [(0,'first'),(7%p,'second')]:
                part=result[which];base=part['particular'];basis=part['basis'];assert base[0]==gauge and satisfy(A,b,base,p) and all(v[0]==0 and satisfy(A,[0]*len(b),v,p) for v in basis)
                generated={tuple((base[j]+sum(c*v[j] for c,v in zip(coeffs,basis)))%p for j in range(4)) for coeffs in itertools.product(range(p),repeat=len(basis))};expected={v for v in itertools.product(range(p),repeat=4) if v[0]==gauge and satisfy(A,b,v,p)};assert generated==expected
            one,two=result['first']['particular'],result['second']['particular'];shifted={j:one[j] for j in range(3) if (two[j]-one[j])%p==7%p};criterion={j:v for j,v in shifted.items() if list(shifted.values()).count(v)==1};assert criterion=={int(k):v for k,v in result['two_solve_pins'].items()}
            invalid=[j for j,v in criterion.items() if j not in actual or actual[j]!=v];assert invalid==oracle['false_two_solve_columns'];false+=bool(invalid);systems+=1
    assert systems==report['nullspace_oracles_passed']==192 and false==report['false_pin_systems']==41
    negative=0
    for kind in ['gauge','same_coordinate','permutation']:
        bad=copy.deepcopy(report)
        if kind=='gauge':bad['alternative_assignments'][1][0]=1
        elif kind=='same_coordinate':bad['alternative_assignments'][1]=bad['alternative_assignments'][0]
        else:bad['full_permutation_witnesses'][1][1]=0
        try:verify_counterexample(bad)
        except AssertionError:negative+=1
        else:raise AssertionError('Damaged certificate accepted')
    audit=dict(status='PASS_TWO_SOLVE_RULE_COUNTEREXAMPLE_AND_NULLSPACE_ORACLES',small_systems=systems,small_assignments_enumerated=assignments,main_assignments_enumerated=6889,full_permutation_witnesses=2,false_two_solve_systems=false,damaged_certificates_rejected=negative,report_sha256=sha(HERE/'report.json'),code_sha256=sha(__file__),seconds=time.monotonic()-start,scope='Counterexample to general inference rule under canonical free-zero solves, not a replay/verdict on external GFSystem or its16actual pins; exact nullspace linear determinacy, conservative with extra injectivity; no Noita fit/key/solution.')
    with (HERE/'audit.json').open('x') as f:json.dump(audit,f,indent=2)
    print(json.dumps(audit,indent=2))
if __name__=='__main__':main()
