import concurrent.futures,json,math,multiprocessing,random,time
from core import HERE,ROOT,sha,digest,save,physical,native_batch
PARAM=[83,33,8,41]
def clone(states):return[dict(key=v['key'][:],energy=v['energy'],rng=v['rng'])for v in states]
def starts(rows):
    result=[]
    for i in range(16):
        key=list(range(83));random.Random(911100+i).shuffle(key);result.append(dict(key=key,energy=physical(rows,key,PARAM)[0],rng=911200+i))
    return result
def fit(tag,rows,pool):
    temps=[.25*32**(i/15)for i in range(16)];states=starts(rows);initial=clone(states)
    i=min(range(16),key=lambda i:(states[i]['energy'],i));best=dict(key=states[i]['key'][:],energy=states[i]['energy'],round=-1,replica=i)
    exchange=random.Random(911999);rounds=[];start=time.perf_counter();stop='ROUND_CAP'
    for r in range(256):
        before=clone(states);requests=[(rows,PARAM,v['key'],temps[i],v['rng'],16384)for i,v in enumerate(states)]
        outputs=list(pool.map(native_batch,requests));states=[dict(key=o['key'][:],energy=o['energy'],rng=o['rng'])for o in outputs]
        for i,o in enumerate(outputs):
            assert sorted(o['key'])==sorted(o['best_key'])==list(range(83))and sum(o['stats'][2:])==o['stats'][1]<=o['stats'][0]<=16384
            if o['best_energy']<best['energy']:best=dict(key=o['best_key'][:],energy=o['best_energy'],round=r,replica=i)
        swaps=[]
        for i in range(r%2,15,2):
            j=i+1;Ei,Ej=states[i]['energy'],states[j]['energy'];delta=(1/temps[i]-1/temps[j])*(Ei-Ej);p=1. if delta>=0 else math.exp(delta);u=exchange.random();accepted=u<p
            swaps.append(dict(i=i,j=j,energies=[Ei,Ej],probability=p,u=u,accepted=accepted))
            if accepted:
                states[i]['key'],states[j]['key']=states[j]['key'],states[i]['key'];states[i]['energy'],states[j]['energy']=states[j]['energy'],states[i]['energy']
        rounds.append(dict(round=r,before=before,batches=outputs,exchanges=swaps,after=clone(states),best=dict(best,key=best['key'][:]),elapsed=time.perf_counter()-start))
        save(tag+'_progress.json',dict(rounds=len(rounds),best=best,elapsed=time.perf_counter()-start))
        if r%8==0 or not best['energy']:print(tag,'ROUND',r,'best',best['energy'],'exchanges',sum(v['accepted']for v in swaps),'/',len(swaps),'elapsed',round(time.perf_counter()-start,2),flush=True)
        if best['energy']==0:stop='ZERO_ENERGY';break
        if time.perf_counter()-start>=600:stop='TIME_GUARD';break
    E,heads=physical(rows,best['key'],PARAM);assert E==best['energy'];result=dict(tag=tag,status='TERMINAL',parameter=PARAM,starts=initial,temperatures=temps,rounds=rounds,best=best,
               best_energy=E,best_virtual_heads=heads,stop=stop,seconds=time.perf_counter()-start,
               total_proposals=sum(b['stats'][0]for r in rounds for b in r['batches']),total_uphill_accepts=sum(b['stats'][2]for r in rounds for b in r['batches']))
    save(tag+'.json',result);print(tag,'TERMINAL',stop,'best',E,'seconds',result['seconds'],flush=True);return result
def main():
    assert not(HERE/'result.json').exists()and not(HERE/'control.json').exists()
    pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS'
    for name,h in pre['hashes'].items():assert sha(ROOT/name)==h,name
    src=json.loads((HERE/'source.json').read_bytes());rawpath=ROOT/'data/corpus.json';raw=json.loads(rawpath.read_bytes());actual=[raw['full'][n]for n in raw['names']];assert sum(map(len,actual))==1036
    files=list(HERE.glob('*.py'))+[HERE/name for name in ['PLAN.md','preflight.json','source.json','anneal.c','anneal.dll','build.json']]+[rawpath]
    frozen={str(p.relative_to(ROOT)):sha(p)for p in files}
    save('manifest.json',dict(parameter=PARAM,temperatures=[.25*32**(i/15)for i in range(16)],workers=16,round_cap=256,proposals_per_batch=16384,seconds_guard=600,
                             actual_cells=1036,control_cells=1036,source_sha256=sha(HERE/'source.json'),source_key_sha256=digest(src['key']),source_words_sha256=digest(src['words']),
                             no_GT_in_optimizer_requests=True,all_actual_exposed=True,coordinates='zero-based/header-inclusive/half-open',hashes=frozen))
    frozen[str((HERE/'manifest.json').relative_to(ROOT))]=sha(HERE/'manifest.json')
    gate=False;target=None
    with concurrent.futures.ProcessPoolExecutor(max_workers=16,mp_context=multiprocessing.get_context('spawn'))as pool:
        control=fit('control',src['rows'],pool);exactkey=control['best']['key']==src['key'];exactheads=control['best_virtual_heads']==src['words'];gate=control['best_energy']==0 and exactkey and exactheads
        save('control_gate.json',dict(recovery_gate=gate,exact_key=exactkey,exact_heads=exactheads));print('CONTROL GATE',gate,flush=True)
        if gate:target=fit('actual',actual,pool)
    result=dict(status='TERMINAL',parameter=PARAM,recovery_gate=gate,actual_run=target is not None,control_sha256=sha(HERE/'control.json'),actual_sha256=sha(HERE/'actual.json')if target else None,
                control_best=control['best_energy'],actual_best=target['best_energy']if target else None,hashes=frozen,no_historical_solution_claim=True)
    save('result.json',result);print(json.dumps({k:v for k,v in result.items()if k!='hashes'},indent=2))
if __name__=='__main__':main()
