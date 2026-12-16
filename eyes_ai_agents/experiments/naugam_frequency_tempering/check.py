import itertools,json,math,random,time
from collections import Counter
from core import *

def rebuild(cfg):
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());actual=[raw['full'][n]for n in raw['names']]
    key=random.Random(cfg['root_seed']).sample([],0)+list(range(83));random.Random(cfg['root_seed']).shuffle(key)
    order=list(range(41));random.Random(cfg['assignment_seed']).shuffle(order);weights=dict(zip(order,cfg['rank_weights']))
    # Use ciphertext tuples as trie nodes, stationary slots plus clock as state.
    members={};children={};paths=[];extents=[25,25,25,6,10,6,21,21,21];nodeorder=[()]
    for i,(row,L)in enumerate(zip(actual,extents)):
        path=[]
        for t in range(1,L+1):
            node=tuple(row[1:t+1]);parent=node[:-1]
            if node not in members:
                members[node]=[];nodeorder.append(node);children.setdefault(parent,[]).append(node)
            members[node].append(i);path.append(node)
        paths.append(path)
    outputs=[]
    for biased in [False,True]:
        rng=random.Random(cfg['draw_seed']);states={(): (key[:],8)};heads={};draws=[]
        def pick(choices):
            u=rng.random();draws.append(u);ws=[weights[h]if biased else 1 for h in choices];x=u*sum(ws)
            for h,w in zip(choices,ws):
                x-=w
                if x<0:return h
            raise AssertionError()
        for parent in nodeorder:
            used=[]
            for node in children.get(parent,[]):
                slots,clock=states[parent];forbidden=set()
                for i in members[node]:forbidden.update([key[41+i],key[(41+i+33)%83]])
                choices=[h for h in range(41)if h not in used and slots[(h-clock)%83]not in forbidden]
                h=pick(choices);used.append(h);heads[node]=h;updated=slots[:];q=(h-clock)%83;j=(q+33)%83;updated[q],updated[j]=updated[j],updated[q]
                states[node]=(updated,(clock+8)%83)
        words=[];rows=[]
        for i,(path,row)in enumerate(zip(paths,actual)):
            word=[41+i]+[heads[node]for node in path]
            word.extend(pick(list(range(41)))for _ in range(len(row)-len(word)));words.append(word)
            slots=key[:];clock=0;ct=[]
            for h in word:
                q=(h-clock)%83;ct.append(slots[q]);j=(q+33)%83;slots[q],slots[j]=slots[j],slots[q];clock=(clock+8)%83
            rows.append(ct)
        outputs.append(dict(key=key,private_weights=[weights[h]for h in range(41)],words=words,rows=rows,draws=draws))
    assert outputs[0]['draws']==outputs[1]['draws']
    return outputs

def main():
    begin=time.perf_counter();cfg=json.loads((HERE/'config.json').read_bytes());C=costs(cfg);param=cfg['parameter'];r=json.loads((HERE/'result.json').read_bytes())
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h,name
    assert r['actual_run']is False and not(HERE/'actual.json').exists()
    regenerated=rebuild(cfg);endpoints=0;outcomes=[]
    def evaluate(rows,key):
        assert sorted(key)==list(range(83));v=literal(rows,key,param,C);return v['fitness'],v['bad']
    for case in range(2):
        src=json.loads((HERE/f'source{case}.json').read_bytes());out=json.loads((HERE/f'control{case}.json').read_bytes());summary=r['outcomes'][case]
        for name in ['key','private_weights','words','rows']:assert src[name]==regenerated[case][name],name
        assert src['body_label_coverage']==len({c for row in src['rows']for c in row[1:]})
        assert src['body_head_coverage']==len({h for row in src['words']for h in row[1:]})
        assert summary['result_sha256']==sha(HERE/f'control{case}.json')
        truth=literal(src['rows'],src['key'],param,C);assert truth['bad']==0 and truth['heads']==src['words']
        temps=[4096*.25*32**(i/15)for i in range(16)];assert out['temperatures']==temps
        states=[]
        for i in range(16):
            key=list(range(83));random.Random(cfg['start_seed']+i).shuffle(key);E,b=evaluate(src['rows'],key)
            states.append(dict(key=key,fitness=E,bad=b,rng=cfg['native_seed']+i))
        assert out['starts']==states;i=min(range(16),key=lambda i:(states[i]['fitness'],i));best=dict(states[i],key=states[i]['key'][:],round=-1,replica=i)
        rng=random.Random(cfg['exchange_seed']);selected=None;total=0;uphill=0;stop='ROUND_CAP'
        for rr,record in enumerate(out['rounds']):
            assert record['round']==rr and record['before']==states
            assert len(record['batches'])==16
            nextstates=[]
            for i,batch in enumerate(record['batches']):
                for a,b,c in [('key','fitness','bad'),('best_key','best_fitness','best_bad')]:
                    assert evaluate(src['rows'],batch[a])==(batch[b],batch[c]);endpoints+=1
                stats=batch['stats'];assert sum(stats[2:])==stats[1]<=stats[0]<=cfg['batch'];assert batch['rng']!=0
                total+=stats[0];uphill+=stats[2]
                assert batch['best_fitness']<=min(states[i]['fitness'],batch['fitness'])
                if batch['valid_key']is not None:
                    assert evaluate(src['rows'],batch['valid_key'])==(batch['valid_fitness'],0);endpoints+=1
                else:assert stats[0]==cfg['batch']
                nextstates.append(dict(key=batch['key'][:],fitness=batch['fitness'],bad=batch['bad'],rng=batch['rng']))
                if batch['best_fitness']<best['fitness']:best=dict(key=batch['best_key'][:],fitness=batch['best_fitness'],bad=batch['best_bad'],round=rr,replica=i)
            valid=[i for i,b in enumerate(record['batches'])if b['valid_key']is not None]
            if valid:
                i=min(valid,key=lambda i:(record['batches'][i]['valid_fitness'],i));batch=record['batches'][i]
                selected=dict(key=batch['valid_key'][:],fitness=batch['valid_fitness'],bad=0,round=rr,replica=i,kind='valid_proposal');stop='PHYSICAL_ZERO'
            states=nextstates;expected=[]
            for i in range(rr%2,15,2):
                j=i+1;Ei,Ej=states[i]['fitness'],states[j]['fitness'];z=(1/temps[i]-1/temps[j])*(Ei-Ej);p=1 if z>=0 else math.exp(z);u=rng.random();accept=u<p
                expected.append(dict(i=i,j=j,energies=[Ei,Ej],probability=p,u=u,accepted=accept))
                if accept:
                    for field in ['key','fitness','bad']:states[i][field],states[j][field]=states[j][field],states[i][field]
            assert record['exchanges']==expected and record['after']==states and record['best']==best
            if selected is not None:assert rr==len(out['rounds'])-1
            elif record['elapsed']>=cfg['seconds_guard']:assert rr==len(out['rounds'])-1;stop='TIME_GUARD'
        if selected is None:selected=dict(best,kind='weighted_best')
        assert selected==out['selected']and out['stop']==stop and total==out['proposals']and uphill==out['uphill']
        if stop=='ROUND_CAP':assert len(out['rounds'])==cfg['round_cap']
        replay=literal(src['rows'],selected['key'],param,C);assert replay['heads']==out['heads']
        assert(summary['fitness'],summary['bad'],summary['truth_fitness'])==(replay['fitness'],replay['bad'],truth['fitness'])
        assert summary['exact_root']==(selected['key']==src['key'])and summary['exact_heads']==(out['heads']==src['words'])
        outcomes.append(dict(summary,rounds=len(out['rounds']),uphill=uphill,body_label_coverage=src['body_label_coverage'],body_head_coverage=src['body_head_coverage'],
                             true_root_positions=sum(x==y for x,y in zip(selected['key'],src['key'])),stop=stop))
    save('audit.json',dict(status='PASS',outcomes=outcomes,batch_endpoints=endpoints,independent_stationary_source_regeneration=True,
         all_proposals_replayed=False,result_sha256=sha(HERE/'result.json'),checker_sha256=sha(HERE/'check.py'),seconds=time.perf_counter()-begin))
    print('AUDIT PASS',endpoints,'endpoints',round(time.perf_counter()-begin,3),'seconds')
if __name__=='__main__':main()
