import concurrent.futures,json,math,multiprocessing,random,time
from core import HERE,ROOT,sha,digest,save,source,physical,native_batch
def clone(states):return[dict(key=v['key'][:],energy=v['energy'],rng=v['rng'])for v in states]
def main():
    assert not(HERE/'result.json').exists();pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS'
    # PLAN was updated only to make the native stream seeds explicit before
    # this run; all semantic preflight inputs/code/binary stay unchanged.
    for name,h in pre['hashes'].items():
        if name!=str((HERE/'PLAN.md').relative_to(ROOT)):assert sha(ROOT/name)==h,name
    src=json.loads((HERE/'source.json').read_bytes());assert source()==src and physical(src['rows'],src['key'],src['parameter'])==(0,src['words'])
    rawpath=ROOT/'data/corpus.json';raw=json.loads(rawpath.read_bytes());assert sum(map(len,raw['full'].values()))==1036
    temps=[0.25*32**(i/15)for i in range(16)];states=[]
    for i in range(16):
        key=list(range(29));random.Random(910100+i).shuffle(key);states.append(dict(key=key,energy=physical(src['rows'],key,src['parameter'])[0],rng=910200+i))
    starts=clone(states);best_index=min(range(16),key=lambda i:(states[i]['energy'],i));best=dict(key=states[best_index]['key'][:],energy=states[best_index]['energy'],round=-1,replica=best_index)
    paths=list(HERE.glob('*.py'))+[HERE/name for name in ['PLAN.md','preflight.json','anneal.c','anneal.dll','build.json','source.json']]+[rawpath]
    frozen={str(p.relative_to(ROOT)):sha(p)for p in paths}
    save('manifest.json',dict(parameter=src['parameter'],source_sha256=sha(HERE/'source.json'),temperatures=temps,starts=starts,
                             proposals_per_batch=16384,round_cap=64,seconds_guard=120,workers=16,benchmark_cells=348,target_cells=1036,actual_fit=False,
                             all_actual_exposed=True,coordinates='zero-based/header-inclusive/half-open',hashes=frozen))
    frozen[str((HERE/'manifest.json').relative_to(ROOT))]=sha(HERE/'manifest.json')
    exchange=random.Random(910999);rounds=[];start=time.perf_counter();stop='ROUND_CAP'
    with concurrent.futures.ProcessPoolExecutor(max_workers=16,mp_context=multiprocessing.get_context('spawn'))as pool:
      for r in range(64):
        before=clone(states);requests=[(src['rows'],src['parameter'],v['key'],temps[i],v['rng'],16384)for i,v in enumerate(states)]
        outputs=list(pool.map(native_batch,requests));states=[dict(key=o['key'][:],energy=o['energy'],rng=o['rng'])for o in outputs]
        for i,o in enumerate(outputs):
            assert sorted(o['key'])==list(range(29))and sorted(o['best_key'])==list(range(29))and sum(o['stats'][2:])==o['stats'][1]<=o['stats'][0]<=16384
            if o['best_energy']<best['energy']:best=dict(key=o['best_key'][:],energy=o['best_energy'],round=r,replica=i)
        swaps=[]
        for i in range(r%2,15,2):
            j=i+1;Ei,Ej=states[i]['energy'],states[j]['energy'];delta=(1/temps[i]-1/temps[j])*(Ei-Ej);probability=1.0 if delta>=0 else math.exp(delta);u=exchange.random();accept=u<probability
            swaps.append(dict(i=i,j=j,energies=[Ei,Ej],u=u,probability=probability,accepted=accept))
            if accept:
                states[i]['key'],states[j]['key']=states[j]['key'],states[i]['key'];states[i]['energy'],states[j]['energy']=states[j]['energy'],states[i]['energy']
        rounds.append(dict(round=r,before=before,batches=outputs,exchanges=swaps,after=clone(states),best=dict(best,key=best['key'][:]),elapsed=time.perf_counter()-start))
        save('progress.json',dict(rounds=len(rounds),best=best,elapsed=time.perf_counter()-start))
        if r%4==0 or not best['energy']:print('ROUND',r,'best',best['energy'],'exchange',sum(v['accepted']for v in swaps),'/',len(swaps),'elapsed',round(time.perf_counter()-start,2),flush=True)
        if best['energy']==0:stop='ZERO_ENERGY';break
        if time.perf_counter()-start>=120:stop='TIME_GUARD';break
    elapsed=time.perf_counter()-start;bad,words=physical(src['rows'],best['key'],src['parameter']);assert bad==best['energy']
    exactkey=best['key']==src['key'];exactheads=words==src['words'];gate=bad==0 and exactkey and exactheads
    result=dict(status='TERMINAL',stop=stop,source_seed=910000,parameter=src['parameter'],starts=starts,temperatures=temps,rounds=rounds,best=best,
                best_virtual_heads=words,best_energy=bad,exact_key=exactkey,exact_heads=exactheads,recovery_gate=gate,
                total_proposals=sum(b['stats'][0]for r in rounds for b in r['batches']),total_uphill_accepts=sum(b['stats'][2]for r in rounds for b in r['batches']),
                seconds=elapsed,workers=16,benchmark_cells=348,actual_cells_loaded=1036,actual_fit=False,full83_recovery_established=False,hashes=frozen)
    save('result.json',result);print(json.dumps({k:v for k,v in result.items()if k not in ['starts','temperatures','rounds','best_virtual_heads','hashes','best']},indent=2))
if __name__=='__main__':main()
