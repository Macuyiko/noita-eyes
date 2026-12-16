import concurrent.futures,json,math,multiprocessing,random,time
from core import HERE,ROOT,sha,save,score,physical,native_batch
from source_model import PARAM,HORIZONS
def clone(states):return[dict(key=v['key'][:],energy=v['energy'],rng=v['rng'])for v in states]
def fit(tag,rows,pool):
    temps=[.25*32**(i/15)for i in range(16)];states=[]
    for i in range(16):
        key=list(range(83));random.Random(911100+i).shuffle(key);states.append(dict(key=key,energy=score(rows,key,PARAM),rng=911200+i))
    starts=clone(states);i=min(range(16),key=lambda i:(states[i]['energy'],i));fullbest=dict(key=states[i]['key'][:],energy=states[i]['energy'],stage=-1,round=-1,replica=i,kind='initial')
    exchange=random.Random(911999);stages=[];globalround=0;begin=time.perf_counter();stop='SCHEDULE_COMPLETE';done=False
    for stage,L in enumerate(HORIZONS):
        prefix=[row[:min(len(row),L+1)]for row in rows];incoming=clone(states)
        for v in states:v['energy']=score(prefix,v['key'],PARAM)
        stage_start=clone(states);i=min(range(16),key=lambda i:(states[i]['energy'],i));stagebest=dict(key=states[i]['key'][:],energy=states[i]['energy'],round=-1,replica=i)
        history=[];stage_stop='PREFIX_ROUND_CAP'
        for localround in range(32):
            before=clone(states);requests=[(prefix,PARAM,v['key'],temps[i],v['rng'],16384)for i,v in enumerate(states)]
            outputs=list(pool.map(native_batch,requests));states=[dict(key=o['key'][:],energy=o['energy'],rng=o['rng'])for o in outputs];fullscores=[]
            for i,o in enumerate(outputs):
                assert sorted(o['key'])==sorted(o['best_key'])==list(range(83))and sum(o['stats'][2:])==o['stats'][1]<=o['stats'][0]<=16384
                if o['best_energy']<stagebest['energy']:stagebest=dict(key=o['best_key'][:],energy=o['best_energy'],round=localround,replica=i)
                values={kind:score(rows,o['key'if kind=='current'else'best_key'],PARAM)for kind in ['current','best']};fullscores.append(values)
                for kind in ['current','best']:
                    if values[kind]<fullbest['energy']:
                        fullbest=dict(key=o['key'if kind=='current'else'best_key'][:],energy=values[kind],stage=stage,round=localround,replica=i,kind=kind)
            swaps=[]
            for i in range(globalround%2,15,2):
                j=i+1;Ei,Ej=states[i]['energy'],states[j]['energy'];delta=(1/temps[i]-1/temps[j])*(Ei-Ej);p=1. if delta>=0 else math.exp(delta);u=exchange.random();accepted=u<p
                swaps.append(dict(i=i,j=j,energies=[Ei,Ej],probability=p,u=u,accepted=accepted))
                if accepted:
                    states[i]['key'],states[j]['key']=states[j]['key'],states[i]['key'];states[i]['energy'],states[j]['energy']=states[j]['energy'],states[i]['energy']
            history.append(dict(local_round=localround,global_round=globalround,before=before,batches=outputs,full_scores=fullscores,
                                exchanges=swaps,after=clone(states),stage_best=dict(stagebest,key=stagebest['key'][:]),full_best=dict(fullbest,key=fullbest['key'][:]),elapsed=time.perf_counter()-begin))
            globalround+=1;save(tag+'_progress.json',dict(stage=stage,horizon=L,local_round=localround,global_rounds=globalround,stage_best=stagebest['energy'],full_best=fullbest['energy'],elapsed=time.perf_counter()-begin))
            if fullbest['energy']==0:stage_stop=stop='FULL_ZERO';done=True;break
            if time.perf_counter()-begin>=600:stage_stop=stop='TIME_GUARD';done=True;break
            if stagebest['energy']==0:stage_stop='PREFIX_ZERO';break
        stages.append(dict(stage=stage,horizon=L,cell_count=sum(map(len,prefix)),incoming=incoming,start=stage_start,rounds=history,stop=stage_stop,stage_best=stagebest))
        print(tag,'STAGE',L,stage_stop,'prefixbest',stagebest['energy'],'fullbest',fullbest['energy'],'rounds',globalround,'seconds',round(time.perf_counter()-begin,2),flush=True)
        if done:break
    E,heads=physical(rows,fullbest['key'],PARAM);assert E==fullbest['energy']
    result=dict(tag=tag,status='TERMINAL',parameter=PARAM,horizons=HORIZONS,temperatures=temps,starts=starts,stages=stages,best=fullbest,best_energy=E,best_virtual_heads=heads,
                stop=stop,global_rounds=globalround,seconds=time.perf_counter()-begin,
                total_proposals=sum(o['stats'][0]for s in stages for r in s['rounds']for o in r['batches']),
                total_uphill_accepts=sum(o['stats'][2]for s in stages for r in s['rounds']for o in r['batches']))
    save(tag+'.json',result);return result
def main():
    assert not(HERE/'result.json').exists()and not(HERE/'control0.json').exists();pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS'
    for name,h in pre['hashes'].items():assert sha(ROOT/name)==h,name
    rawpath=ROOT/'data/corpus.json';raw=json.loads(rawpath.read_bytes());actual=[raw['full'][name]for name in raw['names']];assert sum(map(len,actual))==1036
    srcs=[json.loads((HERE/('source'+str(i)+'.json')).read_bytes())for i in range(2)]
    paths=list(HERE.glob('*.py'))+[HERE/name for name in ['PLAN.md','preflight.json','source0.json','source1.json','anneal.c','anneal.dll','build.json']]+[rawpath]
    frozen={str(p.relative_to(ROOT)):sha(p)for p in paths};save('manifest.json',dict(parameter=PARAM,horizons=HORIZONS,workers=16,stage_round_cap=32,proposals_per_batch=16384,maximum_total_proposals=67108864,
         seconds_guard_per_case=600,actual_cells=1036,no_GT_in_requests=True,all_actual_exposed=True,coordinates='zero-based/header-inclusive/half-open',hashes=frozen))
    frozen[str((HERE/'manifest.json').relative_to(ROOT))]=sha(HERE/'manifest.json');outcomes=[];gates=[]
    with concurrent.futures.ProcessPoolExecutor(max_workers=16,mp_context=multiprocessing.get_context('spawn'))as pool:
        for i,src in enumerate(srcs):
            out=fit('control'+str(i),src['rows'],pool);gate=out['best_energy']==0 and out['best']['key']==src['key']and out['best_virtual_heads']==src['words']
            outcomes.append(out);gates.append(gate);print('CONTROL',i,'GATE',gate,flush=True)
        target=fit('actual',actual,pool)if all(gates)else None
    result=dict(status='TERMINAL',parameter=PARAM,control_gates=gates,actual_run=target is not None,
                control_bests=[out['best_energy']for out in outcomes],actual_best=target['best_energy']if target else None,
                case_hashes={out['tag']:sha(HERE/(out['tag']+'.json'))for out in outcomes+([target]if target else[])},hashes=frozen,no_historical_solution_claim=True)
    save('result.json',result);print(json.dumps({k:v for k,v in result.items()if k!='hashes'},indent=2))
if __name__=='__main__':main()
