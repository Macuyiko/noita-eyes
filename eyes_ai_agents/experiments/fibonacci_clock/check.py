"""Independent matrix clocks, cyclic-position witnesses and finite certificates."""
import collections,copy,functools,gzip,hashlib,itertools,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def mul(A,B,n):return tuple(sum(A[2*i+k]*B[2*k+j] for k in range(2))%n for i in range(2) for j in range(2))
def power(t,n):
    answer=(1,0,0,1);M=(0,1,1,1)
    while t:
        if t&1:answer=mul(answer,M,n)
        M=mul(M,M,n);t//=2
    return answer
@functools.lru_cache(None)
def coeff(t,n):return power(t,n)[:2]
def phase(a,b,t,n):x,y=coeff(t,n);return (a*x+b*y)%n
@functools.lru_cache(None)
def allowed(a,b,times,n,K):
    clocks=[phase(a,b,t,n) for t in times]
    return frozenset(v for v in range(n) if all((v-k)%n<K for k in clocks))
def verify(data,cert,n=83,K=41):
    a,b=cert['primer'];assert 0<=a<n and 0<=b<n
    if cert['status']=='REJECT_EMPTY':
        j=cert['panel'];c=cert['label'];times=tuple(t for t,v in enumerate(data[j]) if v==c)
        assert times and list(times)==cert['times'] and not allowed(a,b,times,n,K)
    elif cert['status']=='REJECT_HALL':
        row=data[cert['panel']];U=cert['hall']['labels'];assert U and len(set(U))==len(U);V=set()
        for c in U:
            assert c in row;V.update(allowed(a,b,tuple(t for t,v in enumerate(row) if v==c),n,K))
        assert sorted(V)==cert['hall']['slots'] and len(V)<len(U)
    else:
        assert cert['status']=='UNKNOWN_SHARED_KEY' and len(cert['panel_matchings'])==len(data)
        for row,match in zip(data,cert['panel_matchings']):
            q={int(c):v for c,v in match.items()};assert set(q)==set(row) and len(set(q.values()))==len(q)
            for c,v in q.items():assert v in allowed(a,b,tuple(t for t,z in enumerate(row) if z==c),n,K)
def main():
    r=json.loads((P/'report.json').read_text());assert r['status']=='FINITE_FIBONACCI_CLOCK_SCREEN_COMPLETE' and r['producer_sha256']==sha(P/'run.py') and r['protocol_sha256']==sha(P/'PROTOCOL.md') and r['certificates_sha256']==sha(P/'certificates.json.gz') and r['preflight_sha256']==sha(P/'preflight.json') and r['sources_sha256']==sha(P/'sources.json.gz') and r['source_lead_cache_sha256']==sha(ROOT/'experiments/nullhex_sources/open2.json')
    assert power(168,83)==(1,0,0,1);divisors=[d for d in range(1,168) if 168%d==0]
    for d in divisors:
        A=power(d,83);assert ((A[0]-1)*(A[3]-1)-A[1]*A[2])%83!=0
    # Thus every nonzero state has exact168period; all6889states partition.
    assert r['cycle_decomposition']['histogram']=={'1':1,'168':41} and r['cycle_decomposition']['state_count']==6889 and 41*168+1==6889
    pf=json.loads((P/'preflight.json').read_text());tiny_q_checks=0;tiny_phase_checks=0;nonshared=0
    for case in pf['cases']:
        data=case['data'];assert len(case['results'])==25
        for index,stored in enumerate(case['results']):
            cert=stored['result'];a,b=divmod(index,5);assert cert['primer']==[a,b];verify(data,cert,5,2);panel=[0,0];shared=0
            for q in itertools.permutations(range(5)):
                tiny_q_checks+=1;goodpanels=[]
                for j,row in enumerate(data):
                    good=[]
                    for beta in range(5):
                        tiny_phase_checks+=1
                        if all((q[c]-beta-phase(a,b,t,5))%5<2 for t,c in enumerate(row)):good.append(beta)
                    panel[j]+=bool(good);goodpanels.append(bool(good))
                shared+=all(goodpanels)
            assert panel==stored['panel_permutation_counts'] and shared==stored['shared_q_count'] and (cert['status']=='UNKNOWN_SHARED_KEY')==all(panel)
            nonshared+=bool(all(panel) and not shared)
    forced=0
    for n in (3,5):
        for a,b,e in itertools.product(range(n),repeat=3):
            x,y=a,b
            for t in range(12):assert (x+e)%n==phase((a+e)%n,(b+e)%n,t,n);x,y=y,(x+y+e)%n
            forced+=1
    assert forced==pf['constant_forcing_checks']==152
    corpus=json.loads((ROOT/'data/corpus.json').read_text());raw=[corpus['full'][name] for name in corpus['names']];assert sha(ROOT/'data/corpus.json')==r['corpus_sha256'] and sum(map(len,raw))==r['actual_cells_loaded']==1036 and sum(2*len(row)//3 for row in raw)==r['actual_constraint_cells']==688 and r['actual_suffix_used']==0 and r['actual_key'] is None
    with gzip.open(P/'sources.json.gz','rt',encoding='utf8') as f:sources=json.load(f)
    sourcecells=0;prefix_slots=0
    for i,(source,stored) in enumerate(zip(sources,r['positives'])):
        rng=random.Random(141001+i);q=list(range(83));rng.shuffle(q);a,b=(0,0) if i==0 else (rng.randrange(83),rng.randrange(83));beta=[rng.randrange(83) for _ in raw];words=[[rng.randrange(41) for _ in row] for row in raw]
        assert source['q']==q and source['primer']==[a,b] and source['beta']==beta and source['words']==words and source['key_sha256']==digest([q,[a,b],beta]) and stored['source_sha256']==digest(source)
        for j,(row,word) in enumerate(zip(source['panels'],words)):
            for t,(c,p) in enumerate(zip(row,word)):
                # Physical cyclic output alphabet, locate the emitted raw label.
                cipher_alphabet=[q.index(v) for v in range(83)];rotation=(beta[j]+phase(a,b,t,83))%83
                assert cipher_alphabet[(p+rotation)%83]==c and (q[c]-rotation)%83==p;sourcecells+=1
                if t<2*len(row)//3:assert 0<=(q[c]-beta[j]-phase(a,b,t,83))%83<41;prefix_slots+=1
        verify([row[:2*len(row)//3] for row in source['panels']],stored['result'])
    assert len(sources)==len(r['positives'])==32 and sourcecells==33152
    with gzip.open(P/'certificates.json.gz','rt',encoding='utf8') as f:all_certificates=json.load(f)
    checked=0;screens=[]
    for index,(summary,certificates) in enumerate(zip(r['screens'],all_certificates)):
        rename=list(range(83))
        if index:random.Random(141099+index).shuffle(rename)
        assert summary['index']==index and summary['rename']==rename;data=[[rename[c] for c in row[:2*len(row)//3]] for row in raw]
        assert summary['raw_prefix_sha256']==digest(data) and summary['results_sha256']==digest(certificates) and len(certificates)==6889
        for i,cert in enumerate(certificates):assert cert['primer']==list(divmod(i,83));verify(data,cert);checked+=1
        counts=dict(collections.Counter(c['status'] for c in certificates));survivors=[c['primer'] for c in certificates if c['status']=='UNKNOWN_SHARED_KEY'];assert counts==summary['counts'] and survivors==summary['survivors'];screens.append({'index':index,'counts':counts,'survivors':survivors})
    assert len(screens)==len(all_certificates)==17
    damaged=0;empty=next(c for c in all_certificates[0] if c['status']=='REJECT_EMPTY');hall=next(c for c in all_certificates[0] if c['status']=='REJECT_HALL');train=[row[:2*len(row)//3] for row in raw]
    for which in range(3):
        bad=copy.deepcopy(empty if which<2 else hall)
        if which==0:bad['primer'][0]=-1
        elif which==1:bad['times']=bad['times'][:-1]
        else:bad['hall']['slots']=[83]
        try:verify(train,bad)
        except AssertionError:damaged+=1
    assert damaged==3
    out={'status':'PASS_ALL_PRIMERS_PANEL_OFFSET_INVARIANT_CERTIFICATES','actual_counts':screens[0]['counts'],'actual_survivors':screens[0]['survivors'],'screens':17,'primer_certificates_checked':checked,'tiny_q_checks':tiny_q_checks,'tiny_panel_phase_checks':tiny_phase_checks,'tiny_separate_matchings_without_shared_q':nonshared,'period168_proper_divisors_checked':divisors,'positive_full_cells':sourcecells,'positive_prefix_slot_checks':prefix_slots,'constant_forcing_checks':forced,'damage_cases':damaged,'producer_sha256':sha(P/'run.py'),'checker_sha256':sha(__file__),'report_sha256':sha(P/'report.json')}
    (P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
