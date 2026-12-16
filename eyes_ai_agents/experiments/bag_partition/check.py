"""Independent literal bag-block, partition-tree and frozen suffix audit."""
import copy,gzip,hashlib,itertools,json,random
from collections import Counter
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
LIMITS={'states':50000,'new_predicates':200000,'queries':10000000,'seconds':120}
def members(mask,n):
    value=int(mask,16) if isinstance(mask,str) else mask;assert 0<value<1<<n
    return frozenset(v for v in range(n) if value>>v&1)
def phase_sets(rows,pool):
    L=len(pool);out=[]
    for row in rows:
        positions={v:[] for v in pool};i=0
        for v in row:
            if v in pool:positions[v].append(i);i+=1
        good=[]
        for t in range(L):
            if all(len({(i-t)//L for i in ps})==len(ps) for ps in positions.values()):good.append(t)
        out.append(good)
    return out
def validate(r,rows,n,cap,greedy=False):
    assert r['n']==n and r['cap']==cap and r['limits']==LIMITS
    assert 0<=r['states']<=LIMITS['states'] and 0<=r['queries']<=LIMITS['queries'] and 0<=r['new_predicates']<=LIMITS['new_predicates'] and len(r['nodes'])<=r['states']
    cache={}
    def good(pool):
        if pool not in cache:cache[pool]=all(phase_sets(rows,pool))
        return cache[pool]
    pair=[{b for b in range(n) if a!=b and not good(frozenset({a,b}))} for a in range(n)]
    assert [int(x,16) for x in r['pair_bad']]==[sum(1<<b for b in bad) for bad in pair]
    def state(x):
        R=frozenset(v for v in range(n) if int(x['remaining'],16)>>v&1);assert 0<=int(x['remaining'],16)<1<<n
        pools=tuple(members(p,n) for p in x['pools']);assert len(pools)<=cap and all(good(p) for p in pools)
        flattened=[v for p in pools for v in p];assert len(flattened)==len(set(flattened)) and set(flattened)==set(range(n))-R
        return R,pools
    decoded=[state(x) for x in r['nodes']]
    for i,x in enumerate(r['nodes']):
        R,pools=decoded[i];v=x['variable'];assert v in R
        options=[j for j,p in enumerate(pools) if good(p|{v})]
        if len(pools)<cap:options.append(len(pools))
        assert len(x['children'])==len(options) and {j for j,_ in x['children']}==set(options)
        for j,child in x['children']:
            assert isinstance(child,int) and 0<=child<i;new=list(pools)
            if j==len(pools):new.append(frozenset({v}))
            else:new[j]|={v}
            assert decoded[child]==(R-{v},tuple(new))
    if r['status']=='UNSAT':
        assert isinstance(r['root'],int) and 0<=r['root']<len(decoded) and decoded[r['root']]==(frozenset(range(n)),())
        seen=set();todo=[r['root']]
        while todo:
            i=todo.pop()
            if i in seen:continue
            seen.add(i);todo.extend(c for _,c in r['nodes'][i]['children'])
        assert len(seen)==len(decoded)
    elif r['status']=='SAT':
        assert r['root'] is None and 1<=len(r['pools'])<=cap;ps=[frozenset(p) for p in r['pools']];flat=[v for p in r['pools'] for v in p];assert len(flat)==n and sorted(flat)==list(range(n)) and all(p==sorted(set(p)) for p in r['pools']) and all(good(p) for p in ps) and r['prefix_phases']==[phase_sets(rows,p) for p in ps]
        if greedy:
            assert not r['nodes'] and r['states']==n+1;pools=[];remaining=set(range(n))
            while remaining:
                def existing(v):return [i for i,p in enumerate(pools) if good(p|{v})]
                v=min(remaining,key=lambda v:(len(existing(v)),-len(pair[v]),v));opts=existing(v)
                if opts:j=min(opts,key=lambda j:(-len(pools[j]),j));pools[j]=pools[j]|{v}
                else:assert len(pools)<cap;pools.append(frozenset({v}))
                remaining.remove(v)
            assert pools==ps
    else:
        assert r['status']=='UNKNOWN' and r['root'] is None
        if r['limit']=='STATE_CAP':assert r['states']==LIMITS['states']
        elif r['limit']=='PREDICATE_CAP':assert r['new_predicates']==LIMITS['new_predicates']
        elif r['limit']=='QUERY_CAP':assert r['queries']==LIMITS['queries']
        else:assert r['limit']=='TIME_SAFETY' and r['seconds']>=LIMITS['seconds']
    return len(decoded)
def suffix(r,full,h,names):
    selected=[[min(ts) for ts in pool] for pool in r['prefix_phases']];failures=[];draws=0
    for k,pool in enumerate(r['pools']):
        L=len(pool);poolset=set(pool)
        for m,row in enumerate(full):
            i=0;last={};t=selected[k][m];cut=2*len(row)//3
            for pos,v in enumerate(row):
                if pos<h or v not in poolset:continue
                block=(i-t)//L
                if pos>=cut:draws+=1
                if last.get(v)==block:
                    assert pos>=cut;failures.append({'panel':names[m],'position':pos,'pool':k,'raw':v,'projected_position':i,'initial_partial_length':t,'block':block})
                last[v]=block;i+=1
    assert draws==348
    return {'frozen_key_sha256':digest([r['pools'],selected]),'selected_prefix_phases':selected,'suffix_draws':draws,'suffix_duplicate_violations':len(failures),'first_failure':min(failures,key=lambda x:(names.index(x['panel']),x['position'])) if failures else None,'all_violations':failures}
def main():
    s=json.loads((P/'inputs.json').read_text());report=json.loads((P/'report.json').read_text());pf=json.loads((P/'preflight.json').read_text())
    for k,path in {'corpus_sha256':ROOT/'data/corpus.json','protocol_sha256':P/'PROTOCOL.md','prepare_sha256':P/'prepare.py','solver_sha256':P/'solve.py','matched_source_sha256':P.parent/'common_clock_probe/inputs.json'}.items():assert s[k]==sha(path)
    assert s['limits']==LIMITS and s['cap']==30 and report['inputs_sha256']==pf['inputs_sha256']==sha(P/'inputs.json') and report['producer_sha256']==pf['producer_sha256']==sha(P/'run.py') and report['preflight_sha256']==sha(P/'preflight.json')
    actual=json.loads((ROOT/'data/corpus.json').read_text())['full'];rows=list(actual.values());lengths=list(map(len,rows));assert s['names']==list(actual) and s['lengths']==lengths and sum(lengths)==1036
    rename=list(range(83));random.Random(169100).shuffle(rename);matched=list(json.loads((P.parent/'common_clock_probe/inputs.json').read_text())['controls'][0]['raw'].values());expected=[{'name':'target','rows':rows},{'name':'global','rows':[[rename[v] for v in row] for row in rows],'rename':rename},{'name':'matched','rows':matched}];assert s['datasets']==expected
    maskpath=ROOT/'results/conditional_gap.json';assert sha(maskpath)=='45327159476eb2f6acae0f6d3eb70fb3b1b7929396338bcefd28106fbbb44c4b';mask=json.loads(maskpath.read_text())['mask_fixed_indices'];mapping={};nonglobal=False
    for (name,row),out in zip(actual.items(),matched):
        perm={};cut=2*len(row)//3;assert len(row)==len(out) and Counter(row[:cut])==Counter(out[:cut]) and Counter(row[cut:])==Counter(out[cut:]) and all(row[t]==out[t] for t in mask[name]) and all(a!=b for a,b in zip(out,out[1:]))
        for a,b in zip(row,out):
            if a in perm:assert perm[a]==b
            perm[a]=b
            if a in mapping and mapping[a]!=b:nonglobal=True
            mapping[a]=b
        assert len(set(perm.values()))==len(perm)
    assert nonglobal;physical=0
    for j,(h,K) in enumerate([(0,26),(0,30),(1,26),(1,30)]):
        p=s['plants'][j];rng=random.Random(169001+j);labels=list(range(83));rng.shuffle(labels);pools=[sorted(labels[k::K]) for k in range(K)];assert p['name']=='plant'+str(j) and p['seed']==169001+j and p['h']==h and p['K']==K and p['pools']==pools and p['key_sha256']==digest(pools)
        for m,n in enumerate(lengths):
            row=[rng.randrange(83)] if h else [];queues=[];ts=[];plain=[]
            for pool in pools:
                perm=rng.sample(pool,len(pool));t=rng.randrange(len(pool));queues.append(perm[:t]);ts.append(t)
            for _ in range(n-h):
                k=rng.randrange(K)
                if not queues[k]:queues[k]=rng.sample(pools[k],len(pools[k]))
                v=queues[k][0];queues[k]=queues[k][1:];assert v in pools[k];row.append(v);plain.append(k);physical+=1
            assert row==p['rows'][m] and plain==p['codes'][m] and ts==p['phases'][m]
            for k,pool in enumerate(pools):assert ts[k] in phase_sets([row[h:]],set(pool))[0]
    assert len(s['tiny'])==len(pf['cases'])==34;tiny_nodes=0;oracles=0
    for c,receipt in zip(s['tiny'],pf['cases']):
        count=0
        for labels in itertools.product(range(c['cap']),repeat=c['n']):
            if labels[0]!=0 or any(labels[i]>max(labels[:i])+1 for i in range(1,c['n'])):continue
            oracles+=1;ps=[{v for v,k in enumerate(labels) if k==j} for j in range(max(labels)+1)];count+=all(all(phase_sets(c['rows'],pool)) for pool in ps)
        assert count==receipt['oracle_count'] and (receipt['result']['status']=='SAT')==bool(count);tiny_nodes+=validate(receipt['result'],c['rows'],c['n'],c['cap'])
    assert report['gate_passed'] and not report['unrun_plants'] and not report['unrun_actual_control_cases'] and len(report['records'])==10
    cases=[(p['name'],p['rows'],p['h'],p) for p in s['plants']]+[(d['name']+'_h'+str(h),d['rows'],h,None) for h in (0,1) for d in s['datasets']];summary=[];target=None
    for (name,full,h,truth),receipt in zip(cases,report['records']):
        path=P/receipt['artifact']['path'];assert path.name==name+'.json.gz' and sha(path)==receipt['artifact']['sha256']
        with gzip.open(path,'rt',encoding='utf8') as f:r=json.load(f)
        prefix=[row[h:2*len(row)//3] for row in full];assert r['prefix_rows']==prefix and r['name']==name and r['h']==h and r['inputs_sha256']==sha(P/'inputs.json') and r['solver_sha256']==s['solver_sha256'] and r['producer_sha256']==sha(P/'run.py');assert all(r[k]==receipt[k] for k in ('name','h','status','states','queries','new_predicates','seconds')) and receipt['closed_nodes']==len(r['nodes']);validate(r,prefix,83,30,True)
        item={'name':name,'h':h,'status':r['status'],'pool_count':len(r['pools']),'prefix_cells':sum(map(len,prefix)),'prefix_alphabet':len(set(v for row in prefix for v in row)),'artifact_sha256':sha(path),**suffix(r,full,h,s['names'])}
        if truth:item['exact_source_partition']={frozenset(p) for p in r['pools']}=={frozenset(p) for p in truth['pools']};item['source_pools_recovered']=sum(set(p) in [set(q) for q in truth['pools']] for p in r['pools'])
        summary.append(item);print(json.dumps({k:v for k,v in item.items() if k not in ('selected_prefix_phases','all_violations')}),flush=True)
        if name=='target_h0':target=(r,prefix)
    r,prefix=target;damages=0
    for mode in range(3):
        bad=copy.deepcopy(r)
        if mode==0:bad['pools'][0].append(bad['pools'][1][0])
        elif mode==1:bad['prefix_phases'][0][0]=[]
        else:bad['status']='UNSAT';bad['root']=None
        try:validate(bad,prefix,83,30)
        except AssertionError:damages+=1
    assert damages==3;out={'status':'PASS_COUPLED_BAG_PARTITION_AUDIT','summary':summary,'tiny_partition_oracles':oracles,'tiny_closed_proof_nodes':tiny_nodes,'fresh_source_body_cells':physical,'damage_cases':damages,'main_cases':10,'full_actual_symbols_loaded':1036,'inputs_sha256':sha(P/'inputs.json'),'producer_report_sha256':sha(P/'report.json'),'checker_sha256':sha(Path(__file__)),'scope':'Explicit prefix compatibility only; freeze smallest valid prefix phases then suffix bag test. No minimum-pool proof, true key recovery, letters, language, general exclusion or solution. All actual data previously exposed.'};(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='summary'}),flush=True)
if __name__=='__main__':main()
