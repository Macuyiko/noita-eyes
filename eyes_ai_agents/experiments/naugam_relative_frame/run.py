import hashlib,itertools,json,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
SOURCES=['experiments/naugam_nonce_resync_s8/source.json','experiments/naugam_frequency_tempering/source0.json','experiments/naugam_frequency_tempering/source1.json']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n')
def rotate(board,s):return board[-s:]+board[:-s]if s else board[:]
def step(board,c,d,s):
    h=board.index(c);out=board[:];j=(h+d)%len(board);out[h],out[j]=out[j],out[h];return rotate(out,s),h
def frame(A,B):
    phi=[0]*len(A)
    for a,b in zip(A,B):phi[b]=a
    return phi
def trans(x,a,b):return b if x==a else a if x==b else x
def support(phi):return {i for i,v in enumerate(phi)if i!=v}
def parity(phi):return sum(phi[i]>phi[j]for i in range(len(phi))for j in range(i+1,len(phi)))%2
def cycles(phi):
    unseen=set(range(len(phi)));out=[]
    while unseen:
        q=min(unseen);cycle=[]
        while q in unseen:unseen.remove(q);cycle.append(q);q=phi[q]
        if len(cycle)>1:out.append(len(cycle))
    return sorted(out)

def test(A,B,c,d,s,phi=None):
    n=len(A);phi=frame(A,B)if phi is None else phi[:];assert [phi[v]for v in B]==A
    x=phi.index(c);qx=B[(B.index(x)+d)%n];qc=B[(B.index(c)+d)%n]
    predicted=[phi[trans(trans(v,c,qc),x,qx)]for v in range(n)]
    AA,ha=step(A,c,d,s);BB,hb=step(B,c,d,s);actual=frame(AA,BB)
    assert predicted==actual and (ha==hb)==(phi[c]==c)==(predicted[c]==c)
    assert support(predicted)<=support(phi)|{qx,qc}and len(support(predicted))<=len(support(phi))+2
    assert parity(predicted)==parity(phi)
    if ha==hb:assert predicted==phi
    return AA,BB,predicted,dict(c=c,actual_head=ha,reference_head=hb,x=x,qx=qx,qc=qc,frame_before=phi,frame_after=predicted)

def enumerations():
    begin=time.perf_counter();receipt=hashlib.sha256();counts={};checks=0
    def consume(A,B,c,d,s,phi=None):
        nonlocal checks
        AA,BB,p,info=test(A,B,c,d,s,phi);receipt.update(bytes([len(A),d,s,c,info['actual_head'],info['reference_head']])+bytes(A)+bytes(B)+bytes(p)+bytes(AA)+bytes(BB));checks+=1
        if checks%10000==0 and time.perf_counter()-begin>60:raise TimeoutError('Frozen60second producer enumeration guard')
        return AA,BB,p,info
    for n in [3,4]:
        before=checks;perms=[list(p)for p in itertools.permutations(range(n))]
        for A in perms:
            for B in perms:
                for d in range(n):
                    for s in range(n):
                        for c in range(n):consume(A,B,c,d,s)
        counts[f'all_pairs_n{n}']=checks-before
    before=checks
    for A in itertools.permutations(range(5)):
        for d in range(5):
            for s in range(5):
                for c in range(5):consume(list(A),list(range(5)),c,d,s)
    counts['identity_reference_n5']=checks-before;before=checks;perms=[list(p)for p in itertools.permutations(range(5))]
    for A in perms:
        for B in perms:
            for c in range(5):consume(A,B,c,2,1)
    counts['all_pairs_n5_D2S1']=checks-before;before=checks;hist={}
    for key in perms:
        for h in range(5):
            for d in range(1,5):
                for s in range(5):
                    H=key[h];P=key[(h+d)%5];A,_=step(key,H,d,s);B=rotate(key,s);phi=[trans(v,H,P)for v in range(5)];assert phi==frame(A,B)
                    for c in [H,P]:
                        AA,BB,p,info=consume(A,B,c,d,s,phi);generic=len({H,P,info['qx'],info['qc']})==4
                        assert cycles(p)==([4]if generic else[2]);label='four_cycle'if generic else'transposition';hist[label]=hist.get(label,0)+1
    counts['nonce_first_hit_n5']=checks-before;before=checks;perms=[list(p)for p in itertools.permutations(range(4))]
    for A in perms:
        for B in perms:
            for word in itertools.product(range(4),repeat=3):
                AA=A[:];BB=B[:];phi=frame(AA,BB)
                for c in word:AA,BB,phi,_=consume(AA,BB,c,1,1,phi)
    counts['tracked_n4_three_cell_steps']=checks-before
    return dict(checks=checks,counts=counts,nonce_histogram=hist,receipt_sha256=receipt.hexdigest(),seconds=time.perf_counter()-begin)

def trace_source(src,param):
    n,d,s,k=param;panels=[];summary=dict(body_cells=0,post_hit_equal_inputs=0,reference_illegal_reads=0,max_support=0)
    for row,word in zip(src['rows'],src['words']):
        key=src['key'];H=row[0];h=key.index(H);assert h==word[0];P=key[(h+d)%n];A,_=step(key,H,d,s);B=rotate(key,s);phi=[trans(v,H,P)for v in range(n)]
        hit=None;records=[];initial=dict(actual=A[:],reference=B[:],frame=phi[:],H=H,P=P)
        for raw,c in enumerate(row[1:],1):
            before=phi[:];A,B,phi,info=test(A,B,c,d,s,phi);ha=info['actual_head'];hb=info['reference_head']
            assert ha==word[raw]and ha<k
            post_hit=hit is not None and ha==hb
            if hit is None and before[c]!=c:hit=raw
            summary['body_cells']+=1;summary['post_hit_equal_inputs']+=post_hit;summary['reference_illegal_reads']+=hb>=k;summary['max_support']=max(summary['max_support'],len(support(phi)))
            info.update(raw=raw,actual_after=A[:],reference_after=B[:],post_hit_equal=post_hit,reference_illegal=hb>=k)
            records.append(info)
        panels.append(dict(initial=initial,first_hit_raw=hit,records=records))
    return dict(parameter=param,summary=summary,panels=panels)

def main():
    assert not(HERE/'result.json').exists();frozen={str(p.relative_to(ROOT)):sha(p)for p in [HERE/'PLAN.md',HERE/'run.py',ROOT/'data/corpus.json',ROOT/'experiments/naugam_reference_limit/result.json']+[ROOT/name for name in SOURCES]}
    assert sha(ROOT/'data/corpus.json')=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());assert sum(len(raw['full'][n])for n in raw['names'])==1036
    try:finite=enumerations()
    except TimeoutError as error:
        save('result.json',dict(status='PARTIAL_BUDGET',error=str(error),hashes=frozen));raise
    traces=[]
    for i,name in enumerate(SOURCES):
        src=json.loads((ROOT/name).read_bytes());trace=trace_source(src,[83,33,8,41]);trace['source_path']=name;save(f'trace{i}.json',trace);traces.append(trace)
    focus=traces[0]['panels'][7];assert focus['first_hit_raw']==2
    assert focus['records'][2]['post_hit_equal']and focus['records'][2]['actual_head']==1 and focus['records'][2]['reference_head']==1
    w=json.loads((ROOT/'experiments/naugam_reference_limit/result.json').read_bytes())['small']['witness'];small=dict(key=w['key'],rows=[[h]+w['body_ciphertext']for h in w['nonce_labels']],words=[[h]+word for h,word in zip(w['nonce_heads'],w['body_words'])])
    boundary=trace_source(small,w['parameter']);assert all(p['records'][-1]['reference_head']==4 and p['records'][-1]['actual_head']<3 for p in boundary['panels']);save('boundary.json',boundary)
    save('result.json',dict(status='TERMINAL',finite=finite,summaries=[t['summary']for t in traces],boundary=boundary['summary'],hashes=frozen,
         trace_hashes={f'trace{i}.json':sha(HERE/f'trace{i}.json')for i in range(3)},boundary_sha256=sha(HERE/'boundary.json'),actual_fitted=False,
         coordinates='zero-based/header-inclusive/half-open',all_actual_exposed=True,no_cipher_identification=True))
    print(json.dumps(dict(finite=finite,summaries=[t['summary']for t in traces],boundary=boundary['summary']),indent=2))
if __name__=='__main__':main()
