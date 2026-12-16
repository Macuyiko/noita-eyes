"""Pure Python logical/schema audit; imports no encoding, solver or worker."""
import copy,hashlib,itertools,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=lambda v:hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def counter(xs,k,top):
    if k>=len(xs):return [],[],top
    if k==0:return [[-x] for x in xs],[],top
    states=[[top+1+i*k+j for j in range(k)] for i in range(len(xs)-1)];top+=(len(xs)-1)*k;out=[]
    for i,row in enumerate(states):
        out.append([-xs[i],row[0]])
        if i>0:
            out.extend([-states[i-1][j],row[j]] for j in range(k));out.extend([-xs[i],-states[i-1][j-1],row[j]] for j in range(1,k))
    out.extend([-xs[i],-states[i-1][-1]] for i in range(1,len(xs)));return out,states,top
def reference(rows,n,cap):
    Q=[[1+c*n+r for r in range(n)] for c in range(n)];U=[n*n+1+s for s in range(n)];B=[[n*n+n+1+m*n+z for z in range(n)] for m in range(len(rows))];top=n*n+n+len(rows)*n;clauses=[];cs=[]
    for inputs in Q+[[Q[c][r] for c in range(n)] for r in range(n)]:
        clauses.append(inputs[:]);out,state,top=counter(inputs,1,top);clauses.extend(out);cs.append((inputs,state))
    out,state,top=counter(U,cap,top);clauses.extend(out);cs.append((U,state));clauses.append([Q[0][0]])
    for m,row in enumerate(rows):
        for rank in range(n):
            for z in range(n):clauses.append([-Q[row[0]][rank],-B[m][z],U[(z-rank)%n]]);clauses.append([-Q[row[0]][rank],B[m][z],-U[(z-rank)%n]])
        for t,c in enumerate(row[1:]):
            clauses.extend([-Q[c][r],B[m][(r-t)%n]] for r in range(n))
    return {'Q':Q,'U':U,'B':B,'counters':cs,'variables':top,'clauses':clauses}
def text(ctx):return ('p cnf %d %d\n'%(ctx['variables'],len(ctx['clauses']))+''.join(' '.join(str(l) for l in c)+' 0\n' for c in ctx['clauses'])).encode()
def truth_assignment(ctx,rows,q,S):
    n=len(q);true={ctx['Q'][c][r] for c,r in enumerate(q)}|{ctx['U'][s] for s in S}
    for row,bs in zip(rows,ctx['B']):true.update(v for z,v in enumerate(bs) if (z-q[row[0]])%n in S)
    for xs,states in ctx['counters']:
        for i,items in enumerate(states):
            count=sum(v in true for v in xs[:i+1]);true.update(v for j,v in enumerate(items) if count>j)
    return true
def witness(view,S):
    q=view['q'];assert sorted(q)==list(range(83)) and q[0]==0 and len(S)<=37;ctx=reference(view['prefix'],83,37);raw=(P/view['cnf_file']).read_bytes();assert raw==text(ctx) and hashlib.sha256(raw).hexdigest()==view['cnf_sha256'] and (ctx['variables'],len(ctx['clauses']))==(view['variables'],view['clauses'])==(24365,227273);truth=set(view['positive_assignment']);assert truth==truth_assignment(ctx,view['prefix'],q,set(S))
    assert all(any((l>0)==(abs(l) in truth) for l in clause) for clause in ctx['clauses']);return len(ctx['clauses'])
def oracle(rows,n,cap):
    for tail in itertools.permutations(range(1,n)):
        q=(0,)+tail;support=set()
        for row in rows:
            circle=sorted(range(n),key=lambda c:q[c]);at=circle.index(row[0]);circle=circle[at:]+circle[:at]
            for t,c in enumerate(row[1:]):support.add((circle.index(c)-t)%n)
        if len(support)<=cap:return True
    return False
def main():
    old=json.loads((P/'preflight.json').read_text());plain=json.loads((P/'preflight_plain.json').read_text());assert old['status']=='PASS_FACTORED_HEADER_PREFLIGHT' and plain['status']=='PASS_FACTORED_HEADER_PLAIN_PREFLIGHT';assert old['cases']==plain['cases'] and len(old['cases'])==96
    # Restore exact initial protocol by removing only the later labelled additions.
    now=(P/'PROTOCOL.md').read_bytes();start=now.index(b'Runtime clarification BEFORE');end=now.index(b'Preflight: tiny')
    target=old['hashes']['PROTOCOL.md'];candidates=[now[:start].rstrip()+b'\n'*k+now[end:] for k in (1,2,3)]
    restored=next(b for b in candidates if hashlib.sha256(b).hexdigest()==target);(P/'PROTOCOL.initial.md').write_bytes(restored)
    for name,h in old['hashes'].items():assert sha(P/('PROTOCOL.initial.md' if name=='PROTOCOL.md' else 'worker_limited_failure.py' if name=='worker.py' else name))==h
    for name,h in plain['hashes'].items():assert sha(P/name)==h
    assert old['native_sha256']==plain['native_sha256']=='a71abb7099171f9a77d70e4e66b495719cb6ef33b23b9b740e4cf648c8063249'
    negatives=0;tinyclauses=0
    for c in old['cases']:
        assert oracle(c['rows'],c['n'],c['cap'])==c['sat'];ctx=reference(c['rows'],c['n'],c['cap']);assert hashlib.sha256(text(ctx)).hexdigest()==c['cnf_sha256'];tinyclauses+=len(ctx['clauses']);negatives+=not c['sat']
    assert negatives==old['tiny_unsat_proofs_checked']==plain['tiny_unsat_proofs_checked']==44
    counterinputs=0;auxtrials=0
    for n in range(2,5):
        for k in range(n+1):
            cs,states,top=counter(list(range(1,n+1)),k,n)
            for bits in itertools.product((False,True),repeat=n):
                possible=False
                for aux in itertools.product((False,True),repeat=top-n):
                    values=(False,)+bits+aux;auxtrials+=1
                    if all(any(values[abs(l)]==(l>0) for l in c) for c in cs):possible=True;break
                assert possible==(sum(bits)<=k);counterinputs+=1
    inputs=json.loads((P/'known_inputs.json').read_text());assert inputs['status']=='KNOWN_KEY_ENCODING_CHECK_ONLY' and inputs['native_source_fits']==inputs['actual_fits']==inputs['controls_fits']==0 and inputs['gate']=='NOT_RUN_RUNTIME_PREFLIGHT_FAILED' and len(inputs['unrun'])==8 and inputs['code_sha256']==sha(P/'prepare_known.py') and inputs['encoding_sha256']==sha(P/'encoding.py');assert inputs['actual_corpus_sha256']==sha(ROOT/'data/corpus.json')=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';assert sum(inputs['lengths'])==1036
    cells=0;clauses=0
    for j,source in enumerate(inputs['sources']):
        rng=random.Random(179001+j);q=rng.sample(list(range(83)),83);zero=q[0];q=[(r-zero)%83 for r in q];S=sorted(rng.sample(list(range(83)),(26,37)[j]));C=sorted(range(83),key=lambda c:q[c]);assert source['seed']==179001+j and source['q']==q and source['C']==C and source['S']==S and source['key_sha256']==digest([q,S]);raw=[];codes=[]
        for n in inputs['lengths']:
            h=rng.randrange(83);p=[rng.choice(S) for _ in range(n-1)];at=C.index(h);circle=C[at:]+C[:at];row=[h]+[circle[(s+t)%83] for t,s in enumerate(p)];raw.append(row);codes.append(p);cells+=len(p)
        assert raw==source['raw'] and codes==source['body_codes'] and source['body_sha256']==digest(codes)
        rename=list(range(83));random.Random(179101+j).shuffle(rename);assert rename==source['rename'];gauge=q[rename.index(0)];conj=[(q[rename.index(c)]-gauge)%83 for c in range(83)]
        for k,view in enumerate(source['views']):
            expected=raw if k==0 else [[rename[c] for c in row] for row in raw];assert view['raw']==expected and view['q']==(q if k==0 else conj) and view['key_sha256']==digest([view['q'],S]) and view['prefix']==[r[:2*len(r)//3] for r in expected];assert sum(len(r)-1 for r in view['prefix'])==679
            circle=sorted(range(83),key=lambda c:view['q'][c])
            for row,p in zip(expected,codes):
                rotated=circle[circle.index(row[0]):]+circle[:circle.index(row[0])];assert [(rotated.index(c)-t)%83 for t,c in enumerate(row[1:])]==p
            clauses+=witness(view,S)
    assert cells==2054 and clauses==909092
    # Preserve executable failures rather than turning printed PASS into success.
    probe=json.loads((P/'supervisor_probe.json').read_text());fixed=json.loads((P/'fixed_package_probe.json').read_text());assert probe['child_returncode']==3221226505 and [c['returncode'] for c in fixed]==[3221226505,3221226505,0]
    assert not list(P.glob('*_fit.json')) and not list(P.glob('*_job.json'))
    damage=0;view=inputs['sources'][0]['views'][0];S=inputs['sources'][0]['S']
    for k in range(3):
        bad=copy.deepcopy(view)
        if k==0:bad['q'][1]=bad['q'][0]
        elif k==1:bad['positive_assignment'].remove(1)
        else:bad['cnf_sha256']='0'*64
        try:witness(bad,S)
        except AssertionError:damage+=1
    assert damage==3
    out={'status':'PASS_LOGICAL_ENCODING_AUDIT_ONLY','runtime_preflight':'FAILED_NONZERO_NATIVE_EXIT','source_decision_gate':'NOT_RUN','actual_fits':0,'source_native_fits':0,'controls_fits':0,'tiny_cases':96,'tiny_oracle_unsat':44,'tiny_schema_clauses':tinyclauses,'counter_inputs_exhaustive_aux':counterinputs,'counter_aux_trials':auxtrials,'known_original_body_cells':cells,'known_views':4,'known_assignment_clauses':clauses,'clauses_per_known_view':227273,'variables_per_known_view':24365,'damage_cases':damage,'original_protocol_restored_sha256':sha(P/'PROTOCOL.initial.md'),'native_process_failure_code':3221226505,'hashes':{n:sha(P/n) for n in ('PROTOCOL.md','PROTOCOL.initial.md','SEMANTICS.md','PREFLIGHT_STOP.md','encoding.py','rup.py','worker.py','worker_limited_failure.py','preflight.py','preflight.json','preflight_plain.py','preflight_plain.json','PREFLIGHT_EXIT_FAILURE.json','INTERRUPT_RESOLUTION.json','probe_supervisor.py','supervisor_probe.json','probe_supervisor_matrix.py','supervisor_matrix.json','probe_fixed_package.py','fixed_package_probe.json','prepare_known.py','known_inputs.json','check.py')},'scope':'Mathematical factored encoding and supplied known-key clause checks only. Original failed executable preflights remain failures. No actual decision/key/plaintext/language/model exclusion or solution; tiny DRUP44 traces not persisted/rechecked by this audit.'};(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='hashes'}))
if __name__=='__main__':main()
