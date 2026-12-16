import hashlib,itertools,json,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def moved(board,head,d,s):
    n=len(board);positions={c:q for q,c in enumerate(board)};other=board[(head+d)%n];c=board[head]
    positions[c]=(head+d)%n;positions[other]=head;out=[None]*n
    for label,q in positions.items():out[(q+s)%n]=label
    return out
def mapping(A,B):return[A[B.index(c)]for c in range(len(A))]
def lengths(p):
    seen=set();cycles=[]
    for i in range(len(p)):
        if i in seen:continue
        q=i;size=0
        while q not in seen:seen.add(q);size+=1;q=p[q]
        cycles.append(size)
    return cycles
def difference(p):return set(i for i,v in enumerate(p)if i!=v)

def one(A,B,c,d,s,tracked=None):
    n=len(A);pa={c:i for i,c in enumerate(A)};pb={c:i for i,c in enumerate(B)};ha=pa[c];hb=pb[c];phi=mapping(A,B)
    if tracked is not None:assert tracked==phi
    x=B[ha];qx=B[(ha+d)%n];qc=B[(hb+d)%n];prediction=phi[:]
    # Right composition transposes entries at the DOMAIN positions.
    prediction[x],prediction[qx]=prediction[qx],prediction[x];prediction[c],prediction[qc]=prediction[qc],prediction[c]
    AA=moved(A,ha,d,s);BB=moved(B,hb,d,s);actual=mapping(AA,BB)
    assert prediction==actual and (ha==hb)==(phi[c]==c)==(actual[c]==c)
    assert difference(actual)<=difference(phi)|{qx,qc}and len(difference(actual))<=len(difference(phi))+2
    assert(len(phi)-len(lengths(phi)))%2==(len(actual)-len(lengths(actual)))%2
    if ha==hb:assert actual==phi
    branch=None
    if sorted(v for v in lengths(phi)if v>1)==[2]and phi[c]!=c:
        old=difference(phi);generic=len(old|{qx,qc})==4
        assert sorted(v for v in lengths(actual)if v>1)==([4]if generic else[2]);branch='four_cycle'if generic else'transposition'
    return AA,BB,actual,(ha,hb,x,qx,qc,phi),branch

def finite():
    receipt=hashlib.sha256();count=0;counts={};nonce_hist={};all_transposition_branches={}
    def check(A,B,c,d,s,tracked=None):
        nonlocal count
        AA,BB,p,info,branch=one(A,B,c,d,s,tracked);ha,hb,*_=info
        receipt.update(bytes([len(A),d,s,c,ha,hb])+bytes(A)+bytes(B)+bytes(p)+bytes(AA)+bytes(BB));count+=1
        if branch is not None:all_transposition_branches[branch]=all_transposition_branches.get(branch,0)+1
        return AA,BB,p,info
    for n in [3,4]:
        start=count;keys=[list(p)for p in itertools.permutations(range(n))]
        for A in keys:
            for B in keys:
                for d in range(n):
                    for s in range(n):
                        for c in range(n):check(A,B,c,d,s)
        counts[f'all_pairs_n{n}']=count-start
    start=count
    for A in itertools.permutations(range(5)):
        for d in range(5):
            for s in range(5):
                for c in range(5):check(list(A),list(range(5)),c,d,s)
    counts['identity_reference_n5']=count-start;start=count;keys=[list(p)for p in itertools.permutations(range(5))]
    for A in keys:
        for B in keys:
            for c in range(5):check(A,B,c,2,1)
    counts['all_pairs_n5_D2S1']=count-start;start=count
    for key in keys:
        for h in range(5):
            for d in range(1,5):
                for s in range(5):
                    H=key[h];P=key[(h+d)%5];A=moved(key,h,d,s);B=[key[(q-s)%5]for q in range(5)];phi=mapping(A,B)
                    assert phi==[P if c==H else H if c==P else c for c in range(5)]
                    for c in [H,P]:
                        AA,BB,p,info=check(A,B,c,d,s,phi);generic=len({H,P,info[3],info[4]})==4
                        assert sorted(v for v in lengths(p)if v>1)==([4]if generic else[2]);label='four_cycle'if generic else'transposition';nonce_hist[label]=nonce_hist.get(label,0)+1
    counts['nonce_first_hit_n5']=count-start;start=count;keys=[list(p)for p in itertools.permutations(range(4))]
    for A in keys:
        for B in keys:
            for word in itertools.product(range(4),repeat=3):
                AA=A[:];BB=B[:];p=mapping(AA,BB)
                for c in word:AA,BB,p,_=check(AA,BB,c,1,1,p)
    counts['tracked_n4_three_cell_steps']=count-start
    assert count==259428 and counts==dict(all_pairs_n3=972,all_pairs_n4=36864,identity_reference_n5=15000,all_pairs_n5_D2S1=72000,nonce_first_hit_n5=24000,tracked_n4_three_cell_steps=110592)
    assert all_transposition_branches['four_cycle']>0 and all_transposition_branches['transposition']>0
    return dict(checks=count,counts=counts,nonce_histogram=nonce_hist,receipt_sha256=receipt.hexdigest(),additional_branch_audit=all_transposition_branches)

def source_check(src,trace):
    n,d,s,k=trace['parameter'];summary=dict(body_cells=0,post_hit_equal_inputs=0,reference_illegal_reads=0,max_support=0);first_hit_cycles={}
    for panel,row,word in zip(trace['panels'],src['rows'],src['words']):
        key=src['key'];assert key[word[0]]==row[0];A=moved(key,word[0],d,s);B=[key[(q-s)%n]for q in range(n)];phi=mapping(A,B);H=row[0];P=key[(word[0]+d)%n]
        assert panel['initial']==dict(actual=A,reference=B,frame=phi,H=H,P=P);hit=None
        assert len(panel['records'])==len(row)-1
        for raw,(record,c,head)in enumerate(zip(panel['records'],row[1:],word[1:]),1):
            assert A[head]==c and 0<=head<k
            AA,BB,p,info,branch=one(A,B,c,d,s,phi);ha,hb,x,qx,qc,old=info;post_hit=hit is not None and ha==hb
            if hit is None and old[c]!=c:
                hit=raw;label=tuple(sorted(v for v in lengths(p)if v>1));first_hit_cycles[str(label)]=first_hit_cycles.get(str(label),0)+1
                assert branch is not None
            expected=dict(c=c,actual_head=ha,reference_head=hb,x=x,qx=qx,qc=qc,frame_before=old,frame_after=p,
                          raw=raw,actual_after=AA,reference_after=BB,post_hit_equal=post_hit,reference_illegal=hb>=k)
            assert record==expected and ha==head
            summary['body_cells']+=1;summary['post_hit_equal_inputs']+=post_hit;summary['reference_illegal_reads']+=hb>=k;summary['max_support']=max(summary['max_support'],len(difference(p)))
            A,B,phi=AA,BB,p
        assert panel['first_hit_raw']==hit
    assert trace['summary']==summary
    return dict(summary=summary,first_hit_cycles=first_hit_cycles)

def support_check(out):
    assert out['status']=='PASS'and out['script_sha256']==sha(HERE/'support.py')and out['plan_sha256']==sha(HERE/'SUPPORT_PLAN.md')
    for item in out['outcomes']:
        path=HERE/item['trace'];assert item['trace_sha256']==sha(path);trace=json.loads(path.read_bytes());n,d,s,k=trace['parameter']
        counts=dict(body_cells=0,new_head_ties_after_hit=0,exact_posthit_equal=0,conservative_misses=0,initial_pair_false_ties=0,first5_new_ties=0,max_envelope=0);final=[]
        for panel in trace['panels']:
            flags=[False]*n;H=panel['initial']['H'];P=panel['initial']['P'];flags[H]=flags[P]=True;previous_mismatch=False;A=panel['initial']['actual'][:];B=panel['initial']['reference'][:]
            for record in panel['records']:
                c=record['c'];p=mapping(A,B);assert all(flags[q]for q in difference(p));ha=A.index(c);hb=B.index(c);safe=not flags[c]
                if safe:assert ha==hb and hb<k
                if previous_mismatch and safe:
                    counts['new_head_ties_after_hit']+=1
                    counts['first5_new_ties']+=record['raw']<=5
                if previous_mismatch and ha==hb:
                    counts['exact_posthit_equal']+=1;counts['conservative_misses']+=not safe
                counts['initial_pair_false_ties']+=c not in [H,P]and ha!=hb
                if flags[c]:flags[B[(ha+d)%n]]=True;flags[B[(hb+d)%n]]=True
                A=moved(A,ha,d,s);B=moved(B,hb,d,s);p=mapping(A,B);assert all(flags[q]for q in difference(p))
                previous_mismatch|=ha!=hb;counts['body_cells']+=1;counts['max_envelope']=max(counts['max_envelope'],sum(flags))
            final.append(dict(envelope=[q for q in range(n)if flags[q]],last_protected=not flags[panel['records'][-1]['c']]))
        assert item['counts']==counts and item['final']==final
    assert out['outcomes'][0]['counts']['first5_new_ties']==3
    assert all(not p['last_protected']for p in out['outcomes'][-1]['final'])
    return [dict(trace=v['trace'],counts=v['counts'])for v in out['outcomes']]

def main():
    begin=time.perf_counter();r=json.loads((HERE/'result.json').read_bytes());assert r['status']=='TERMINAL'and not r['actual_fitted']
    for path,h in r['hashes'].items():assert sha(ROOT/path)==h,path
    f=finite()
    for name in ['checks','counts','nonce_histogram','receipt_sha256']:assert f[name]==r['finite'][name],name
    outcomes=[];bindings=[]
    for i in range(3):
        name=f'trace{i}.json';assert sha(HERE/name)==r['trace_hashes'][name];trace=json.loads((HERE/name).read_bytes());src=json.loads((ROOT/trace['source_path']).read_bytes())
        assert sum(map(len,src['rows']))==1036;outcomes.append(source_check(src,trace));assert outcomes[-1]['summary']==r['summaries'][i]
        bindings.append(dict(source=trace['source_path'],source_sha256=sha(ROOT/trace['source_path']),key_sha256=digest(src['key']),words_sha256=digest(src['words']),ciphertext_sha256=digest(src['rows'])))
    assert sha(HERE/'boundary.json')==r['boundary_sha256'];trace=json.loads((HERE/'boundary.json').read_bytes());w=json.loads((ROOT/'experiments/naugam_reference_limit/result.json').read_bytes())['small']['witness']
    src=dict(key=w['key'],rows=[[h]+w['body_ciphertext']for h in w['nonce_labels']],words=[[h]+v for h,v in zip(w['nonce_heads'],w['body_words'])]);boundary=source_check(src,trace)
    bindings.append(dict(source='N903boundary',key_sha256=digest(src['key']),words_sha256=digest(src['words']),ciphertext_sha256=digest(src['rows'])))
    assert boundary['summary']==r['boundary']and all(p['records'][-1]['reference_head']==4 and p['records'][-1]['actual_head']<3 for p in trace['panels'])
    focus=json.loads((HERE/'trace0.json').read_bytes())['panels'][7];assert focus['first_hit_raw']==2 and focus['records'][2]['post_hit_equal']and focus['records'][2]['actual_after']!=focus['records'][2]['reference_after']
    side=json.loads((HERE/'support.json').read_bytes());support_audit=support_check(side)
    audit=dict(status='PASS',finite=f,sources=outcomes,boundary=boundary,full_source_physical_cells=3108,source_body_frame_updates=3081,
               support_audit=support_audit,support_sha256=sha(HERE/'support.json'),
               input_bindings=bindings,digest_format='sha256(canonicalJSON sort_keys=True separators comma/colon UTF8)',
               result_sha256=sha(HERE/'result.json'),checker_sha256=sha(HERE/'check.py'),seconds=time.perf_counter()-begin)
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit,indent=2))
if __name__=='__main__':main()
