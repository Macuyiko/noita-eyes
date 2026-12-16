import concurrent.futures,json,math,multiprocessing,random,time
from core import *

def fit(tag,rows,config,pool):
    param=config['parameter'];C=costs(config);temps=[4096*.25*32**(i/15)for i in range(16)];states=[]
    for i in range(16):
        key=list(range(83));random.Random(config['start_seed']+i).shuffle(key);E,bad=score(rows,key,param,C)
        states.append(dict(key=key,fitness=E,bad=bad,rng=config['native_seed']+i))
    def clone(x):return[dict(v,key=v['key'][:])for v in x]
    starts=clone(states);i=min(range(16),key=lambda i:(states[i]['fitness'],i));best=dict(states[i],key=states[i]['key'][:],round=-1,replica=i)
    exchange=random.Random(config['exchange_seed']);history=[];begin=time.perf_counter();stop='ROUND_CAP';selected=None
    for r in range(config['round_cap']):
        before=clone(states);outputs=list(pool.map(native_batch,[(rows,param,C,v['key'],temps[i],v['rng'],config['batch'])for i,v in enumerate(states)]))
        states=[dict(key=o['key'][:],fitness=o['fitness'],bad=o['bad'],rng=o['rng'])for o in outputs]
        for i,o in enumerate(outputs):
            if o['best_fitness']<best['fitness']:best=dict(key=o['best_key'][:],fitness=o['best_fitness'],bad=o['best_bad'],round=r,replica=i)
        valid=[i for i,o in enumerate(outputs)if o['valid_key']is not None]
        if valid:
            i=min(valid,key=lambda i:(outputs[i]['valid_fitness'],i));selected=dict(key=outputs[i]['valid_key'][:],fitness=outputs[i]['valid_fitness'],bad=0,round=r,replica=i,kind='valid_proposal');stop='PHYSICAL_ZERO'
        swaps=[]
        for i in range(r%2,15,2):
            j=i+1;Ei,Ej=states[i]['fitness'],states[j]['fitness'];delta=(1/temps[i]-1/temps[j])*(Ei-Ej);p=1. if delta>=0 else math.exp(delta);u=exchange.random();accepted=u<p
            swaps.append(dict(i=i,j=j,energies=[Ei,Ej],probability=p,u=u,accepted=accepted))
            if accepted:
                for field in ['key','fitness','bad']:states[i][field],states[j][field]=states[j][field],states[i][field]
        elapsed=time.perf_counter()-begin
        history.append(dict(round=r,before=before,batches=outputs,exchanges=swaps,after=clone(states),best=dict(best),elapsed=elapsed))
        save(tag+'_progress.json',dict(round=r,best_fitness=best['fitness'],best_bad=best['bad'],seconds=elapsed))
        if r%16==15:print(tag,r+1,'fitness',best['fitness'],'illegal',best['bad'],'seconds',round(elapsed,2),flush=True)
        if selected is not None:break
        if elapsed>=config['seconds_guard']:stop='TIME_GUARD';break
    if selected is None:selected=dict(best,kind='weighted_best')
    replay=literal(rows,selected['key'],param,C);assert(replay['fitness'],replay['bad'])==(selected['fitness'],selected['bad'])
    out=dict(tag=tag,starts=starts,temperatures=temps,rounds=history,selected=selected,heads=replay['heads'],stop=stop,seconds=time.perf_counter()-begin,
             proposals=sum(o['stats'][0]for r in history for o in r['batches']),uphill=sum(o['stats'][2]for r in history for o in r['batches']))
    save(tag+'.json',out);return out

def main():
    assert not(HERE/'result.json').exists()
    pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS'
    for name,h in pre['hashes'].items():assert sha(ROOT/name)==h,name
    config=json.loads((HERE/'config.json').read_bytes());raw=json.loads((ROOT/'data/corpus.json').read_bytes());assert sum(len(raw['full'][n])for n in raw['names'])==1036
    sources=[json.loads((HERE/('source'+str(i)+'.json')).read_bytes())for i in range(2)]
    frozen=dict(pre['hashes']);frozen[str((HERE/'preflight.json').relative_to(ROOT))]=sha(HERE/'preflight.json')
    outcomes=[]
    with concurrent.futures.ProcessPoolExecutor(max_workers=16,mp_context=multiprocessing.get_context('spawn'))as pool:
        for i,src in enumerate(sources):
            out=fit('control'+str(i),src['rows'],config,pool);truth=literal(src['rows'],src['key'],config['parameter'],costs(config))
            outcomes.append(dict(tag=out['tag'],biased=src['biased'],bad=out['selected']['bad'],fitness=out['selected']['fitness'],truth_fitness=truth['fitness'],
                exact_root=out['selected']['key']==src['key'],exact_heads=out['heads']==src['words'],seconds=out['seconds'],proposals=out['proposals'],
                result_sha256=sha(HERE/(out['tag']+'.json'))))
    save('result.json',dict(status='TERMINAL',actual_run=False,all_actual_exposed=True,coordinates='zero-based/header-inclusive/half-open',outcomes=outcomes,hashes=frozen))
    print(json.dumps(outcomes,indent=2))
if __name__=='__main__':main()
