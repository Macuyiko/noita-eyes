import itertools,json,time
from encode import HERE,ROOT,sha,digest
from oracle import physical_model,scan_cnf
import core_check
PARENT=ROOT/'experiments/naugam_partner_unique'

def exact(tag,parent=None):
    z=json.loads((HERE/(tag+'_schema.json')).read_bytes());r=z['reference'];n,d,s,k=z['parameter']
    if parent:
        old=json.loads((parent/(tag+'_schema.json')).read_bytes())
        assert sha(parent/(tag+'.cnf'))==old['cnf_sha256']
        for field,v in old.items():
            if field not in ['variables','clauses','cnf_sha256']:assert z[field]==v,field
        assert old['variables']==r['base_variables'] and old['clauses']==r['base_clauses']
    # Independently reconstruct appended gates/clauses in allocated order.
    nv=r['base_variables'];clauses=[];ops=[]
    def var():
        nonlocal nv
        nv+=1;return nv
    def clause(*seq):clauses.append(list(seq))
    def mux(sel,t,f):
        y=var();ops.append(['mux',y,sel,t,f])
        for seq in [(-sel,-t,y),(-sel,t,-y),(sel,-f,y),(sel,f,-y)]:clause(*seq)
        return y
    selected=[]
    for size in range(1,max(map(len,z['rows']))):
        groups={}
        for i,row in enumerate(z['rows']):
            if len(row)>size:groups.setdefault(tuple(row[1:size+1]),[]).append(i)
        for prefix,panels in groups.items():
            hs=set(z['rows'][i][0]for i in panels)
            if len(set(prefix))<len(hs) and all(h not in prefix for h in hs):
                selected.append(dict(prefix=list(prefix),panels=panels,distinct_nonces=len(hs)))
    selected.sort(key=lambda x:x['prefix']);assert selected==r['selected']
    children=[{}];edges=[];paths=[]
    for rec in selected:
        node=0;path=[]
        for code in rec['prefix']:
            if code not in children[node]:
                child=len(children);children[node][code]=child;children.append({});edges.append([node,code,child])
            node=children[node][code];path.append(node-1)
        paths.append(path)
    assert edges==r['edges'] and paths==r['paths']
    states=[None]*len(children);root=z['root'];states[0]=root[-s:]+root[:-s]if s else root[:];heads=[]
    def channel(state,hs,code,shift,forward):
        for q,bits in enumerate(state):
            mismatch=[v if not(code>>b&1)else-v for b,v in enumerate(bits)]
            h=(q-shift)%n
            if h<k:
                clause(hs[h],*mismatch)
                if forward:
                    for b,v in enumerate(bits):clause(-hs[h],v if code>>b&1 else-v)
            else:clause(*mismatch)
    for parentnode,code,child in edges:
        source=states[parentnode];hs=[var()for _ in range(k)];heads.append(hs);clause(*hs);prev=None
        for i in range(k-1):
            q=var();ops.append(['copy',q,hs[i]]if prev is None else['or',q,prev,hs[i]])
            clause(-hs[i],q)
            if prev is not None:clause(-prev,q);clause(-hs[i],-prev)
            prev=q
        if k>1:clause(-hs[-1],-prev)
        for h,v in enumerate(hs):
            for b,bit in enumerate(source[h]):clause(-v,bit if code>>b&1 else-bit)
        channel(source,hs,code,0,False);board=list(source)
        for h,H in enumerate(hs):
            j=(h+d)%n
            if j!=h:
                a,b=board[h],board[j]
                board[h]=[mux(H,y,x)for x,y in zip(a,b)]
                board[j]=[mux(H,x,y)for x,y in zip(a,b)]
        states[child]=board[-s:]+board[:-s]if s else board
        channel(states[child],hs,code,(d+s)%n,True)
    assert states==r['states'] and heads==r['heads'] and ops==r['operations']
    assert nv==z['variables'] and len(clauses)==r['added_clauses'] and nv-r['base_variables']==r['added_variables']
    with (HERE/(tag+'.cnf')).open('rb')as stream:
        assert next(stream)==f"p cnf {nv} {z['clauses']}\n".encode()
        if parent:
            with (parent/(tag+'.cnf')).open('rb')as oldstream:
                next(oldstream)
                for i,line in enumerate(oldstream,1):assert next(stream)==line
                assert i==r['base_clauses']
        else:
            for _ in range(r['base_clauses']):assert next(stream)
        for seq in clauses:assert next(stream)==(' '.join(map(str,seq))+' 0\n').encode()
        assert not stream.read()
    assert z['clauses']==r['base_clauses']+len(clauses)
    return dict(tag=tag,old_variables=r['base_variables'],variables=nv,old_clauses=r['base_clauses'],clauses=z['clauses'],
                added_variables=r['added_variables'],added_clauses=len(clauses),reference_edges=len(edges),old_bytes_equal=parent is not None)

def small():
    from pysat.formula import CNF
    from pysat.solvers import Solver
    pre=json.loads((HERE/'preflight.json').read_bytes());total=0;reports=[]
    for rec in pre['cases']:
        tag=rec['tag'];z=json.loads((HERE/(tag+'_schema.json')).read_bytes());expected=[]
        for key in itertools.permutations(range(rec['parameter'][0])):
            total+=1
            if core_check.stationary(rec['rows'],key,rec['parameter'])is not None:expected.append(list(key))
        assert expected==rec['valid_keys'];found=[]
        with Solver(name='cadical195',bootstrap_with=CNF(from_file=str(HERE/(tag+'.cnf'))).clauses)as solver:
            while solver.solve():
                model={abs(v):v>0 for v in solver.get_model()};truth=bytearray([0]+[model[v]for v in range(1,z['variables']+1)])
                scan_cnf(HERE/(tag+'.cnf'),truth);found.append(physical_model(z,truth)['key'])
                solver.add_clause([-v if truth[v]else v for bits in z['root']for v in bits])
        assert sorted(found)==expected;reports.append(dict(**exact(tag),valid_keys=len(found)))
    assert total==20520
    return dict(status='PASS',all_root_permutations=total,cases=reports)

def source():
    assert sha(HERE/'source.json')==sha(PARENT/'source.json')
    src=json.loads((HERE/'source.json').read_bytes());z=json.loads((HERE/'control_schema.json').read_bytes())
    truth=(HERE/'control_known.bin').read_bytes();old=(PARENT/'control_known.bin').read_bytes()
    assert truth[:len(old)]==old and len(truth)==z['variables']+1
    scan_cnf(HERE/'control.cnf',truth);p=physical_model(z,truth)
    assert p['key']==src['key']and p['inputs']==src['words']and p['states_checked']==1037
    assert core_check.stationary(src['rows'],src['key'],src['parameter'])==src['words']
    assert [w[1]for w in src['words']]==[23]*9 and src['words'][7][2]==31 and src['words'][6][2]==14 and src['words'][7][3]==src['words'][6][3]==1
    return dict(status='PASS',key_sha256=digest(src['key']),words_sha256=digest(src['words']),rows_sha256=digest(src['rows']),
                physical_states=p['states_checked'],reference_states=p['reference_states_checked'],inherited_truth_bytes_equal=True)

def main():
    start=time.perf_counter();r=json.loads((HERE/'result.json').read_bytes());assert r['status']=='TERMINAL'
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h,name
    pre=small();formulas=[exact(tag,PARENT)for tag in ['control','actual']];cert=source()
    for rec in r['smokes']:core_check.native(rec)
    src=json.loads((HERE/'source.json').read_bytes());gate=False;reports=[]
    for rec in r['outcomes']:
        report,p=core_check.native(rec)
        if rec['tag']=='control':
            assert report['status']!='UNSATISFIABLE'
            if p is not None:report.update(key_equal=p['key']==src['key'],heads_equal=p['inputs']==src['words']);gate=report['key_equal']and report['heads_equal']
        else:assert gate
        reports.append(report)
    assert r['strict_gate']==gate and r['actual_run']==gate and len(reports)==1+int(gate)
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());z=json.loads((HERE/'actual_schema.json').read_bytes())
    assert z['rows']==[raw['full'][n]for n in raw['names']]and sum(map(len,z['rows']))==1036
    files=list(HERE.glob('*.py'))+list(HERE.glob('*.log'))+list(HERE.glob('*_native.json'))+[HERE/name for name in ['PLAN.md','result.json','before_native.json','preflight.json','source.json','manifest.json','control_known.bin']]
    a=dict(status='PASS',small=pre,formulas=formulas,source=cert,outcomes=reports,strict_gate=gate,actual_run=gate,seconds=time.perf_counter()-start,
           hashes={str(p.relative_to(ROOT)):sha(p)for p in files})
    assert not(HERE/'audit.json').exists();(HERE/'audit.json').write_text(json.dumps(a,indent=2)+'\n')
    print(json.dumps(dict(status='PASS',outcomes=reports,seconds=a['seconds'])))
if __name__=='__main__':main()
