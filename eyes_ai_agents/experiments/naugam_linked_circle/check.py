"""Independent physical positions and pure ground-SMT evaluation; no solver calls."""
import hashlib,itertools,json,random,time
from pathlib import Path
import z3
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def histories(rows):
    prefixes=[()];index={():0};paths={}
    for n,row in rows.items():
        path=[]
        for i in range(1,len(row)+1):
            history=tuple(row[:i])
            if history not in index:index[history]=len(prefixes);prefixes.append(history)
            path.append(index[history])
        paths[n]=path
    return prefixes,index,paths
def decode_positions(rows,key,param):
    p,D,S,K=param;result={}
    for n,row in rows.items():
        positions=[key.index(c)for c in range(p)];heads=[]
        for c in row:
            i=positions[c]
            if i>=K:return None
            heads.append(i);j=(i+D)%p;b=positions.index(j)
            positions[c]=j;positions[b]=i;positions=[(x+S)%p for x in positions]
        result[n]=heads
    return result
def encode_positions(inputs,key,param):
    p,D,S,K=param;result={}
    for n,row in inputs.items():
        positions=[key.index(c)for c in range(p)];out=[]
        for i in row:
            assert 0<=i<K;c=positions.index(i);b=positions.index((i+D)%p);out.append(c)
            positions[c]=(i+D)%p;positions[b]=i;positions=[(x+S)%p for x in positions]
        result[n]=out
    return result
def environment(rows,key,param):
    p,D,S,K=param;w=p.bit_length();di=pow(D,-1,p);prefixes,index,paths=histories(rows);physical=[[key.index(c)for c in range(p)]];env={}
    for node,history in enumerate(prefixes):
        if node:
            parent=index[history[:-1]];c=history[-1];positions=physical[parent].copy();i=positions[c];assert i<K
            b=positions.index((i+D)%p);positions[c]=(i+D)%p;positions[b]=i;physical.append([(x+S)%p for x in positions])
        t=len(history);positions=physical[node];q=[di*(x-t*S)%p for x in positions];ring=[q.index(i)for i in range(p)]
        nxt=[ring[(q[c]+1)%p]for c in range(p)];prv=[ring[(q[c]-1)%p]for c in range(p)]
        for name,array in [('pos',q),('next',nxt),('prev',prv)]:env[f'{name}{node}']=tuple(array+[0]*((1<<w)-p))
        if node:
            parent=index[history[:-1]];c=history[-1];P,N,R=env[f'pos{parent}'],env[f'next{parent}'],env[f'prev{parent}']
            a,b,d=R[c],N[c],N[N[c]];assert len({a,b,c,d})==4
            nn=list(N);nn[a]=b;nn[b]=c;nn[c]=d
            rr=list(R);rr[b]=a;rr[c]=b;rr[d]=c
            pp=list(P);pp[b]=P[c];pp[c]=(P[c]+1)%p
            assert tuple(nn)==env[f'next{node}']and tuple(rr)==env[f'prev{node}']and tuple(pp)==env[f'pos{node}']
    return env,len(prefixes)
def ground(formula,rows,key,param):
    env,nodes=environment(rows,key,param);assertions=z3.parse_smt2_string(formula);cache={};opcounts={}
    def ev(x):
        uid=x.get_id()
        if uid in cache:return cache[uid]
        if z3.is_bv_value(x):value=x.as_long()
        elif x.num_args()==0:
            name=str(x.decl().name());assert name in env;value=env[name]
        else:
            op=str(x.decl().name());args=[ev(a)for a in x.children()];opcounts[op]=opcounts.get(op,0)+1
            if op=='select':value=args[0][args[1]]
            elif op=='store':a=list(args[0]);a[args[1]]=args[2];value=tuple(a)
            elif op=='=':value=args[0]==args[1]
            elif op=='distinct':value=len(set(args))==len(args)
            elif op=='bvult':value=args[0]<args[1]
            elif op=='if':value=args[1]if args[0]else args[2]
            elif op=='bvadd':value=sum(args)&((1<<x.size())-1)
            elif op=='bvmul':value=(args[0]*args[1])&((1<<x.size())-1)
            elif op=='bvurem':assert args[1]!=0;value=args[0]%args[1]
            elif op=='zero_extend':value=args[0]
            else:raise AssertionError(('unsupported operator',op))
        cache[uid]=value;return value
    for i,a in enumerate(assertions):assert ev(a)is True,('false saved SMT assertion',i)
    return dict(assertions=len(assertions),nodes=nodes,ground_AST_nodes=len(cache),operators=opcounts)
def regenerate_source(payload,seed):
    rng=random.Random(seed);key=rng.sample(range(83),83);prefixes,index,paths=histories(payload);children={v:[]for v in range(len(prefixes))}
    for v,prefix in enumerate(prefixes[1:],1):children[index[prefix[:-1]]].append(v)
    head={}
    for v in range(len(prefixes)):
        for child,h in zip(children[v],rng.sample(range(41),len(children[v]))):head[child]=h
    inputs={n:[head[v]for v in path]for n,path in paths.items()};ct=encode_positions(inputs,key,(83,33,8,41))
    return key,inputs,ct
def main():
    begin=time.monotonic();result=json.loads((HERE/'result.json').read_bytes());sources=json.loads((HERE/'sources.json').read_bytes());tiny=json.loads((HERE/'tiny.json').read_bytes())
    for p,h in result['hashes'].items():assert sha(ROOT/p)==h
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,full.values()))==1036
    payload={n:r[1:]for n,r in full.items()};cuts={n:4*len(r)//5 for n,r in payload.items()}
    assert result['cuts']==cuts and sum(cuts.values())==result['training']==817 and sum(len(r)-cuts[n]for n,r in payload.items())==result['reserved']==210
    tiny_checks=[];grounded=0
    for case in tiny:
        rec=case['result'];rows=case['rows'];param=rec['parameter'];p=param[0];valid=[]
        for key in itertools.permutations(range(p)):
            if decode_positions(rows,list(key),param)is not None:valid.append(list(key))
        assert len(valid)==case['valid_keys']and(rec['status']=='sat')==bool(valid)
        formula=(HERE/(rec['name']+'.smt2')).read_text();assert sha(HERE/(rec['name']+'.smt2'))==rec['formula_sha256']
        if rec['status']=='sat':
            assert decode_positions(rows,rec['key'],param)==rec['decoded'];check=ground(formula,rows,rec['key'],param);grounded+=check['assertions']
            # Every brute-force valid physical key is retained by the formula.
            for key in valid:assert ground(formula,rows,key,param)['assertions']==check['assertions']
        tiny_checks.append(dict(name=rec['name'],all_keys=len(list(itertools.permutations(range(p)))),valid_keys=len(valid)))
    source_ground=[]
    for i,src in enumerate(sources):
        key,inputs,ct=regenerate_source(payload,src['seed']);assert key==src['key']and inputs==src['inputs']and ct==src['payload']
        assert digest(key)==src['key_sha256']and digest(inputs)==src['input_sha256']and digest(ct)==src['payload_sha256']
        assert decode_positions(ct,key,result['parameter'])==inputs and histories(ct)[2]==histories(payload)[2]
        coverage=dict(full=len({c for r in ct.values()for c in r}),train=len({c for n,r in ct.items()for c in r[:cuts[n]]}),heads=len({h for n,r in inputs.items()for h in r[:cuts[n]]}))
        assert coverage==src['coverage']
        if i<len(result['sources'])and 'result'in result['sources'][i]:
            rec=result['sources'][i]['result'];rows={n:r[:cuts[n]]for n,r in ct.items()};formula=(HERE/(rec['name']+'.smt2')).read_text()
            assert sha(HERE/(rec['name']+'.smt2'))==rec['formula_sha256']and digest(rows)==rec['rows_sha256']
            check=ground(formula,rows,key,result['parameter']);assert check['nodes']==rec['nodes']
            # The producer queried assertion count after solver.check(); retain
            # that post-native metadata, but validate the saved pre-call formula.
            assert check['assertions']==1+6*result['parameter'][0]+10*(check['nodes']-1)
            check['post_native_receipt_assertions']=rec['assertions'];source_ground.append(check)
    assert len(result['sources'])==1 and result['sources'][0]['result']['status']=='unknown'and result['sources'][0]['result']['reason_unknown']=='timeout'
    assert not result['source_gate']and result['actual']==[]and not result['sources'][0]['recovery']['passed']
    assert not(HERE/'source1.json').exists()and not(HERE/'actual.smt2').exists()and not(HERE/'control.smt2').exists()
    out=dict(passed=True,tiny=tiny_checks,source_known_assignment=source_ground,source_cells_replayed=2054,
             source_gate='FAILED_UNKNOWN',actual='UNRUN',seconds=time.monotonic()-begin,
             hashes={p:sha(HERE/p)for p in ['PLAN.md','run.py','check.py','tiny.json','sources.json','source0.smt2','source0.json','result.json']})
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
