import hashlib,json,math,random
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def literal(rows,key,param):
    n,d,s,k=param;error=0;words=[]
    for row in rows:
        a=key[:];word=[]
        for raw,c in enumerate(row):
            h=a.index(c);word.append(h)
            if raw>0 and h>=k:error+=1
            j=(h+d)%n;a[h],a[j]=a[j],a[h]
            if s:a=a[-s:]+a[:-s]
        words.append(word)
    return error,words
def main():
    r=json.loads((HERE/'result.json').read_bytes());assert r['status']=='TERMINAL'
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h,name
    pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS'
    for name,h in pre['hashes'].items():
        if name!=str((HERE/'PLAN.md').relative_to(ROOT)):assert sha(ROOT/name)==h,name
    # Preserve/prove the sole pre-optimizer clarification to the plan.
    current=(HERE/'PLAN.md').read_bytes()
    old=current.replace(b'16uninformed root starts from independent fixedseeds910100+i; native\nxorshift states initially910200+i. No true-key\n',b'16uninformed root starts from independent fixedseeds910100+i; no true-key\n')
    assert hashlib.sha256(old).hexdigest()==pre['hashes'][str((HERE/'PLAN.md').relative_to(ROOT))]
    (HERE/'preflight_PLAN.md').write_bytes(old)
    clarification=dict(stage='before optimizer/source evaluation',change='made native stream seeds910200+i explicit',preflight_plan_sha256=hashlib.sha256(old).hexdigest(),optimizer_plan_sha256=sha(HERE/'PLAN.md'),source_schedule_temperature_budget_changed=False)
    (HERE/'plan_seed_clarification.json').write_text(json.dumps(clarification,indent=2)+'\n')
    src=json.loads((HERE/'source.json').read_bytes());assert src['seed']==910000 and src['parameter']==[29,12,2,14]
    rng=random.Random(910000);key=list(range(29));rng.shuffle(key);lengths=[34,35,40,34,46,41,40,40,38]
    words=[[14+i]+[rng.randrange(14)for _ in range(size-1)]for i,size in enumerate(lengths)]
    assert key==src['key']and words==src['words']and list(map(len,src['rows']))==lengths and sum(lengths)==348
    assert literal(src['rows'],key,src['parameter'])==(0,words)
    for name in ['key','words','rows']:assert digest(src[name])==src[name+'_sha256']
    temps=[0.25*32**(i/15)for i in range(16)];assert temps==r['temperatures'];states=[]
    for i in range(16):
        start=list(range(29));random.Random(910100+i).shuffle(start)
        states.append(dict(key=start,energy=literal(src['rows'],start,src['parameter'])[0],rng=910200+i))
    assert states==r['starts']and all(v['key']!=key for v in states)
    best_i=min(range(16),key=lambda i:(states[i]['energy'],i));best=dict(key=states[best_i]['key'][:],energy=states[best_i]['energy'],round=-1,replica=best_i)
    exchange=random.Random(910999);attempted=uphill=endpoints=exchange_attempts=exchange_accepts=0;last_elapsed=0
    assert 1<=len(r['rounds'])<=64
    for index,round in enumerate(r['rounds']):
        assert round['round']==index and round['before']==states and round['elapsed']>=last_elapsed;last_elapsed=round['elapsed']
        assert len(round['batches'])==16;after=[]
        for i,b in enumerate(round['batches']):
            assert sorted(b['key'])==sorted(b['best_key'])==list(range(29))
            assert literal(src['rows'],b['key'],src['parameter'])[0]==b['energy']
            assert literal(src['rows'],b['best_key'],src['parameter'])[0]==b['best_energy'];endpoints+=2
            assert 0<=b['best_energy']<=min(states[i]['energy'],b['energy'])
            total,accepted,up,down,neutral=b['stats'];assert accepted==up+down+neutral and 0<=accepted<=total<=16384
            if b['best_energy']>0:assert total==16384
            attempted+=total;uphill+=up;after.append(dict(key=b['key'][:],energy=b['energy'],rng=b['rng']))
            if b['best_energy']<best['energy']:best=dict(key=b['best_key'][:],energy=b['best_energy'],round=index,replica=i)
        expected_links=list(range(index%2,15,2));assert [v['i']for v in round['exchanges']]==expected_links
        for swap in round['exchanges']:
            i=swap['i'];j=i+1;assert swap['j']==j and swap['energies']==[after[i]['energy'],after[j]['energy']]
            delta=(1/temps[i]-1/temps[j])*(after[i]['energy']-after[j]['energy']);prob=1.0 if delta>=0 else math.exp(delta);u=exchange.random();accepted=u<prob
            assert swap['u']==u and swap['probability']==prob and swap['accepted']==accepted
            exchange_attempts+=1;exchange_accepts+=accepted
            if accepted:
                after[i]['key'],after[j]['key']=after[j]['key'],after[i]['key'];after[i]['energy'],after[j]['energy']=after[j]['energy'],after[i]['energy']
        assert round['after']==after and round['best']==best;states=after
        if best['energy']==0:assert index==len(r['rounds'])-1
    assert best==r['best']and attempted==r['total_proposals']and uphill==r['total_uphill_accepts']
    E,selectedwords=literal(src['rows'],best['key'],src['parameter']);assert E==r['best_energy']and selectedwords==r['best_virtual_heads']
    gate=E==0 and best['key']==src['key']and selectedwords==src['words'];assert gate==r['recovery_gate']and r['exact_key']==(best['key']==src['key'])and r['exact_heads']==(selectedwords==src['words'])
    assert gate and r['stop']=='ZERO_ENERGY'and r['seconds']<120 and r['actual_fit']is False and r['full83_recovery_established']is False
    assert r['workers']==16 and r['benchmark_cells']==348 and r['actual_cells_loaded']==1036
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());assert sum(map(len,raw['full'].values()))==1036
    # Independently repeat the frozen1000proposal sampler trace, which uses
    # literal scoring and a separate Python RNGimplementation from nativeC.
    from preflight import python_batch
    from core import native_batch
    request=([[0,1,1,2,3,2,0,4]],[5,1,1,2],[3,1,4,0,2],1.3,910888,1000)
    assert python_batch(*request)==native_batch(request)
    a=dict(status='PASS',exact_source_key_and_all348_heads=True,uninformed_starts_verified=True,batch_endpoints_independently_scored=endpoints,
           all_exchange_decisions_replayed=True,exchanges=[exchange_accepts,exchange_attempts],total_proposals=attempted,total_uphill_accepts=uphill,
           full_proposal_replay_scope='1000preflightproposals, not all512148productionproposals',
           no_target_fit=True,no_full83_capability_claim=True,result_sha256=sha(HERE/'result.json'),checker_sha256=sha(HERE/'check.py'))
    (HERE/'audit.json').write_text(json.dumps(a,indent=2)+'\n');print(json.dumps(a,indent=2))
if __name__=='__main__':main()
