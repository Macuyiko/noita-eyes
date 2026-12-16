import hashlib,itertools,json,math,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];PARAM=[83,33,8,41];HORIZONS=[4,8,16,24,40,64,96,144]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def physical(rows,key):
    E=0;words=[]
    for row in rows:
        board=key[:];word=[]
        for raw,c in enumerate(row):
            h=board.index(c);word.append(h);E+=raw>0 and h>=41;j=(h+33)%83;board[h],board[j]=board[j],board[h];board=board[-8:]+board[:-8]
        words.append(word)
    return E,words
def verify_case(case,rows):
    assert case['parameter']==PARAM and case['horizons']==HORIZONS;temps=[.25*32**(i/15)for i in range(16)];assert case['temperatures']==temps
    states=[]
    for i in range(16):
        key=list(range(83));random.Random(911100+i).shuffle(key);states.append(dict(key=key,energy=physical(rows,key)[0],rng=911200+i))
    assert states==case['starts'];i=min(range(16),key=lambda i:(states[i]['energy'],i));best=dict(key=states[i]['key'][:],energy=states[i]['energy'],stage=-1,round=-1,replica=i,kind='initial')
    rng=random.Random(911999);globalround=proposals=uphill=endpoints=0;lastelapsed=0;stage_results=[]
    for g,stage in enumerate(case['stages']):
        L=HORIZONS[g];prefix=[row[:min(len(row),L+1)]for row in rows]
        assert stage['stage']==g and stage['horizon']==L and stage['cell_count']==sum(map(len,prefix))and stage['incoming']==states
        for state in states:state['energy']=physical(prefix,state['key'])[0]
        assert stage['start']==states;i=min(range(16),key=lambda i:(states[i]['energy'],i));stagebest=dict(key=states[i]['key'][:],energy=states[i]['energy'],round=-1,replica=i)
        assert 1<=len(stage['rounds'])<=32
        for local,record in enumerate(stage['rounds']):
            assert record['local_round']==local and record['global_round']==globalround and record['before']==states and record['elapsed']>=lastelapsed;lastelapsed=record['elapsed'];after=[]
            for i,b in enumerate(record['batches']):
                assert sorted(b['key'])==sorted(b['best_key'])==list(range(83))
                assert physical(prefix,b['key'])[0]==b['energy']and physical(prefix,b['best_key'])[0]==b['best_energy']
                assert b['best_energy']<=min(states[i]['energy'],b['energy'])
                attempted,accepted,up,down,neutral=b['stats'];assert up+down+neutral==accepted<=attempted<=16384
                if b['best_energy']>0:assert attempted==16384
                proposals+=attempted;uphill+=up;endpoints+=2;after.append(dict(key=b['key'][:],energy=b['energy'],rng=b['rng']))
                if b['best_energy']<stagebest['energy']:stagebest=dict(key=b['best_key'][:],energy=b['best_energy'],round=local,replica=i)
                values={kind:physical(rows,b['key'if kind=='current'else'best_key'])[0]for kind in ['current','best']};assert values==record['full_scores'][i]
                for kind in ['current','best']:
                    if values[kind]<best['energy']:best=dict(key=b['key'if kind=='current'else'best_key'][:],energy=values[kind],stage=g,round=local,replica=i,kind=kind)
            assert [v['i']for v in record['exchanges']]==list(range(globalround%2,15,2))
            for ex in record['exchanges']:
                i=ex['i'];j=i+1;assert ex['j']==j and ex['energies']==[after[i]['energy'],after[j]['energy']]
                delta=(1/temps[i]-1/temps[j])*(after[i]['energy']-after[j]['energy']);p=1. if delta>=0 else math.exp(delta);u=rng.random();accepted=u<p
                assert ex['probability']==p and ex['u']==u and ex['accepted']==accepted
                if accepted:after[i]['key'],after[j]['key']=after[j]['key'],after[i]['key'];after[i]['energy'],after[j]['energy']=after[j]['energy'],after[i]['energy']
            assert after==record['after']and stagebest==record['stage_best']and best==record['full_best'];states=after;globalround+=1
            if local<len(stage['rounds'])-1:assert best['energy']>0 and record['elapsed']<600 and stagebest['energy']>0
        assert stagebest==stage['stage_best']
        if stage['stop']=='PREFIX_ZERO':assert stagebest['energy']==0 and best['energy']>0 and lastelapsed<600
        elif stage['stop']=='PREFIX_ROUND_CAP':assert len(stage['rounds'])==32 and stagebest['energy']>0
        elif stage['stop']=='FULL_ZERO':assert best['energy']==0
        elif stage['stop']=='TIME_GUARD':assert lastelapsed>=600
        else:raise AssertionError(stage['stop'])
        stage_results.append(dict(horizon=L,cells=stage['cell_count'],rounds=len(stage['rounds']),stop=stage['stop'],prefix_best=stagebest['energy'],full_best=best['energy']))
    assert globalround==case['global_rounds']<=256 and proposals==case['total_proposals']<=67108864 and uphill==case['total_uphill_accepts']
    assert best==case['best']and physical(rows,best['key'])==(case['best_energy'],case['best_virtual_heads'])
    assert case['seconds']>=lastelapsed
    if case['stop']=='SCHEDULE_COMPLETE':assert len(case['stages'])==8 and [row[:145]for row in rows]==rows
    elif case['stop']=='FULL_ZERO':assert best['energy']==0
    else:assert case['stop']=='TIME_GUARD'and lastelapsed>=600
    return dict(tag=case['tag'],stages=stage_results,global_rounds=globalround,proposals=proposals,uphill_accepts=uphill,prefix_AND_full_batch_endpoints_checked=endpoints,
                all_stage_carry_rng_exchange_stop_rules_verified=True,best_energy=best['energy'],seconds=case['seconds'])
def source_check(raw,src):
    rng=random.Random(912000);key=list(range(83));rng.shuffle(key);assert src['seed']==912000 and src['parameter']==PARAM and key==src['key']and src['nonce_heads']==list(range(41,50))
    actual=[raw['full'][n]for n in raw['names']];children=[{}];edges=[];paths=[];members={}
    for i,(row,extent)in enumerate(zip(actual,src['extents'])):
        node=0;path=[]
        for c in row[1:1+extent]:
            if c not in children[node]:child=len(children);children[node][c]=child;children.append({});edges.append([node,c,child])
            node=children[node][c];e=node-1;path.append(e);members.setdefault(e,[]).append(i)
        paths.append(path)
    assert edges==src['edges']and paths==src['paths'];order=[child-1 for kids in children for child in kids.values()];assert [rec['edge']for rec in src['records']]==order
    locs=[None]*len(children);locs[0]={c:q for q,c in enumerate(key)};depth=[0]*len(children);heads={};used={}
    for rec in src['records']:
        e=rec['edge'];parent,_,child=edges[e];assert [rec['parent'],rec['child']]==[parent,child]and rec['members']==members[e]
        t=depth[parent]+1;board=[None]*83
        for c,q in locs[parent].items():board[(q+t*8)%83]=c
        forbidden={key[q]for i in members[e]for q in [41+i,(41+i+33)%83]}
        choices=[h for h in range(41)if h not in used.get(parent,set())and board[h]not in forbidden];assert digest(choices)==rec['choices_sha256']
        h=rng.choice(choices);assert h==rec['head'];used.setdefault(parent,set()).add(h);heads[e]=h
        loc=locs[parent].copy();c=board[h];other=next(a for a,q in loc.items()if q==(loc[c]+33)%83);loc[c],loc[other]=loc[other],loc[c];locs[child]=loc;depth[child]=t
    words=[]
    for i,(row,path)in enumerate(zip(actual,paths)):
        word=[41+i]+[heads[e]for e in path];word+=[rng.randrange(41)for _ in range(len(row)-len(word))];words.append(word)
    assert words==src['words']and physical(src['rows'],key)==(0,words)
    def common(a,b):return next((t for t,(x,y)in enumerate(zip(a[1:],b[1:]))if x!=y),min(len(a),len(b))-1)
    assert [common(src['rows'][i],src['rows'][j])for i,j in itertools.combinations(range(9),2)]==[common(actual[i],actual[j])for i,j in itertools.combinations(range(9),2)]
    assert len({c for row in src['rows']for c in row[1:]})==83 and len({h for word in words for h in word[1:]})==41
    for name in ['key','words','rows']:assert digest(src[name])==src[name+'_sha256']
def main():
    start=time.perf_counter();r=json.loads((HERE/'result.json').read_bytes());assert r['status']=='TERMINAL'
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h,name
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());actual=[raw['full'][n]for n in raw['names']];assert sum(map(len,actual))==1036
    srcs=[json.loads((HERE/('source'+str(i)+'.json')).read_bytes())for i in range(2)]
    assert sha(HERE/'source0.json')==sha(ROOT/'experiments/naugam_nonce_resync_s8/source.json');assert physical(srcs[0]['rows'],srcs[0]['key'])==(0,srcs[0]['words']);source_check(raw,srcs[1])
    gates=[];reports=[]
    for i,src in enumerate(srcs):
        tag='control'+str(i);assert sha(HERE/(tag+'.json'))==r['case_hashes'][tag];case=json.loads((HERE/(tag+'.json')).read_bytes());report=verify_case(case,src['rows'])
        gate=case['best_energy']==0 and case['best']['key']==src['key']and case['best_virtual_heads']==src['words'];gates.append(gate);report.update(recovery_gate=gate,source_root_matches=sum(a==b for a,b in zip(case['best']['key'],src['key'])));reports.append(report)
    assert gates==r['control_gates']
    if all(gates):assert r['actual_run'];reports.append(verify_case(json.loads((HERE/'actual.json').read_bytes()),actual))
    else:assert not r['actual_run']and not(HERE/'actual.json').exists()and not(HERE/'actual_progress.json').exists()
    audit=dict(status='PASS',sources_full1036_regenerated_or_byte_replayed=True,source_pair_prefix_shape_verified=True,outcomes=reports,control_gates=gates,actual_run=r['actual_run'],
               production_all_proposals_replayed=False,result_sha256=sha(HERE/'result.json'),checker_sha256=sha(HERE/'check.py'),seconds=time.perf_counter()-start)
    assert not(HERE/'audit.json').exists();(HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps(dict(status='PASS',gates=gates,actual_run=r['actual_run'],seconds=audit['seconds'],outcomes=[{k:v for k,v in out.items()if k!='stages'}for out in reports]),indent=2))
if __name__=='__main__':main()
