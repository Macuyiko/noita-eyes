import hashlib,json,math,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];PARAM=[83,33,8,41]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def literal(rows,key):
    n,d,s,k=PARAM;E=0;words=[]
    for row in rows:
        board=key[:];word=[]
        for raw,c in enumerate(row):
            h=board.index(c);word.append(h);E+=raw>0 and h>=k
            j=(h+d)%n;board[h],board[j]=board[j],board[h];board=board[-s:]+board[:-s]
        words.append(word)
    return E,words
def verify_case(case,rows):
    temps=[.25*32**(i/15)for i in range(16)];assert case['parameter']==PARAM and case['temperatures']==temps
    states=[]
    for i in range(16):
        key=list(range(83));random.Random(911100+i).shuffle(key);states.append(dict(key=key,energy=literal(rows,key)[0],rng=911200+i))
    assert states==case['starts'];i=min(range(16),key=lambda i:(states[i]['energy'],i));best=dict(key=states[i]['key'][:],energy=states[i]['energy'],round=-1,replica=i)
    rng=random.Random(911999);total=uphill=endpoints=0;edges=[[0,0]for _ in range(15)];last_elapsed=0
    assert 1<=len(case['rounds'])<=256
    for r,record in enumerate(case['rounds']):
        assert record['round']==r and record['before']==states and record['elapsed']>=last_elapsed;last_elapsed=record['elapsed']
        assert len(record['batches'])==16;after=[]
        for i,b in enumerate(record['batches']):
            assert sorted(b['key'])==sorted(b['best_key'])==list(range(83))
            assert literal(rows,b['key'])[0]==b['energy']and literal(rows,b['best_key'])[0]==b['best_energy'];endpoints+=2
            assert 0<=b['best_energy']<=min(states[i]['energy'],b['energy'])
            attempts,accepted,up,down,neutral=b['stats'];assert up+down+neutral==accepted<=attempts<=16384
            if b['best_energy']>0:assert attempts==16384
            total+=attempts;uphill+=up;after.append(dict(key=b['key'][:],energy=b['energy'],rng=b['rng']))
            if b['best_energy']<best['energy']:best=dict(key=b['best_key'][:],energy=b['best_energy'],round=r,replica=i)
        assert [v['i']for v in record['exchanges']]==list(range(r%2,15,2))
        for swap in record['exchanges']:
            i=swap['i'];j=i+1;assert swap['j']==j and swap['energies']==[after[i]['energy'],after[j]['energy']]
            delta=(1/temps[i]-1/temps[j])*(after[i]['energy']-after[j]['energy']);p=1. if delta>=0 else math.exp(delta);u=rng.random();accept=u<p
            assert swap['u']==u and swap['probability']==p and swap['accepted']==accept
            edges[i][0]+=accept;edges[i][1]+=1
            if accept:
                after[i]['key'],after[j]['key']=after[j]['key'],after[i]['key'];after[i]['energy'],after[j]['energy']=after[j]['energy'],after[i]['energy']
        assert after==record['after']and best==record['best'];states=after
        if best['energy']==0:assert r==len(case['rounds'])-1
        if r<len(case['rounds'])-1:assert record['elapsed']<600
    assert best==case['best']and total==case['total_proposals']and uphill==case['total_uphill_accepts']
    E,heads=literal(rows,best['key']);assert E==case['best_energy']and heads==case['best_virtual_heads']
    assert case['seconds']>=last_elapsed
    if case['stop']=='ZERO_ENERGY':assert E==0
    elif case['stop']=='ROUND_CAP':assert len(case['rounds'])==256
    elif case['stop']=='TIME_GUARD':assert last_elapsed>=600
    else:raise AssertionError(case['stop'])
    return dict(tag=case['tag'],stop=case['stop'],rounds=len(case['rounds']),proposals=total,uphill_accepts=uphill,
                independent_batch_best_and_endpoints=endpoints,all_exchanges_replayed=True,edge_acceptances=edges,
                best_energy=E,best_key=best['key'],seconds=case['seconds'],body_invalid_fraction=E/1027)
def main():
    start=time.perf_counter();r=json.loads((HERE/'result.json').read_bytes());assert r['status']=='TERMINAL'
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h,name
    pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS'
    for name,h in pre['hashes'].items():assert sha(ROOT/name)==h,name
    src=json.loads((HERE/'source.json').read_bytes());parent=ROOT/'experiments/naugam_nonce_resync_s8/source.json'
    assert sha(HERE/'source.json')==sha(parent)==pre['source_sha256']
    assert src['parameter']==PARAM and src['seed']==899000 and sum(map(len,src['rows']))==1036
    assert literal(src['rows'],src['key'])==(0,src['words'])
    assert src['words'][6][2]==14 and src['words'][7][2]==31 and src['words'][6][3]==src['words'][7][3]==1
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());actual=[raw['full'][n]for n in raw['names']];assert sum(map(len,actual))==1036
    assert sha(HERE/'control.json')==r['control_sha256'];control=json.loads((HERE/'control.json').read_bytes());C=verify_case(control,src['rows'])
    E,heads=literal(src['rows'],C['best_key']);exactkey=C['best_key']==src['key'];exactheads=heads==src['words'];gate=E==0 and exactkey and exactheads
    storedgate=json.loads((HERE/'control_gate.json').read_bytes());assert storedgate==dict(recovery_gate=gate,exact_key=exactkey,exact_heads=exactheads)
    assert gate==r['recovery_gate'];reports=[C]
    if gate:
        assert r['actual_run']and sha(HERE/'actual.json')==r['actual_sha256'];reports.append(verify_case(json.loads((HERE/'actual.json').read_bytes()),actual))
    else:assert not r['actual_run']and r['actual_sha256']is None and not(HERE/'actual.json').exists()and not(HERE/'actual_progress.json').exists()
    from rng_oracle import python_batch
    from core import native_batch
    key=list(range(83));random.Random(911778).shuffle(key);request=([[0,1,1,2,3,2,0,4]],PARAM,key,1.3,911888,1000)
    assert python_batch(*request)==native_batch(request)
    C.update(exact_source_key=exactkey,exact_source_heads=exactheads,correct_source_root_positions=sum(a==b for a,b in zip(C['best_key'],src['key'])),
             source_head_matches=sum(a==b for row,word in zip(heads,src['words'])for a,b in zip(row,word)))
    audit=dict(status='PASS',outcomes=reports,recovery_gate=gate,actual_run=r['actual_run'],full_source1036_replayed=True,
               source_truth_not_used_in_search=True,production_all_proposals_independently_replayed=False,preflight1000_proposals_exact=True,
               result_sha256=sha(HERE/'result.json'),checker_sha256=sha(HERE/'check.py'),seconds=time.perf_counter()-start)
    assert not(HERE/'audit.json').exists();(HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps(dict(status='PASS',recovery_gate=gate,actual_run=r['actual_run'],outcomes=[{k:v for k,v in out.items()if k not in ['best_key','edge_acceptances']}for out in reports],seconds=audit['seconds']),indent=2))
if __name__=='__main__':main()
