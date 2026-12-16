import gc,itertools,json,math,re,time
import prior_check
from encode import HERE,ROOT,sha,digest
from oracle import physical_model,scan_cnf,parse_model

def exact(tag):
    z=json.loads((HERE/(tag+'_schema.json')).read_bytes());p,d,s,k=z['parameter'];w=z['width']
    assert math.gcd(d,p)==1 and z['prior_variables']+sum(p*(w+1)for _ in z['carriers'])==z['variables']
    prior_check.exact_cnf(tag)
    count=z['prior_clauses'];nextvar=z['prior_variables']+1
    cache={};queries=[];carriers=[]
    with (HERE/(tag+'.cnf')).open('rb')as f:
        assert next(f).split()==[b'p',b'cnf',str(z['variables']).encode(),str(z['clauses']).encode()]
        for _ in range(count):assert f.readline()
        def clause(*lits):
            nonlocal count
            assert f.readline()==(' '.join(map(str,lits))+' 0\n').encode(),(tag,count)
            count+=1
        for panel,row in enumerate(z['rows']):
            stop=next((t for t,c in enumerate(row)if c in row[:t]),len(row))
            for t in range(stop):
                seen=tuple(sorted(row[:t]));code=row[t]
                if seen not in cache:
                    index=len(carriers);cache[seen]=index
                    mask=list(range(nextvar,nextvar+p));nextvar+=p
                    vals=[list(range(nextvar+q*w,nextvar+(q+1)*w))for q in range(p)];nextvar+=p*w
                    item=dict(prior=list(seen),seen=mask,values=vals)
                    assert item==z['carriers'][index];carriers.append(item)
                    for q,v in enumerate(mask):
                        terms=[z['root_matrix'][label][q]for label in seen]
                        clause(-v,*terms)
                        for term in terms:clause(-term,v)
                        for bit in range(w):
                            y=vals[q][bit];dest=vals[(q+d)%p][bit];root=z['root'][q][bit]
                            clause(-v,-y,dest);clause(-v,y,-dest)
                            clause(v,-y,root);clause(v,y,-root)
                index=cache[seen];edge=z['paths'][panel][t]
                for h,selector in enumerate(z['heads'][edge]):
                    bits=carriers[index]['values'][(h-t*s)%p]
                    for bit,y in enumerate(bits):clause(-selector,y if code&(1<<bit)else-y)
                queries.append(dict(panel=panel,raw=t,edge=edge,target=code,carrier=index))
        assert not f.read(1) and count==z['clauses'] and nextvar==z['variables']+1
    assert queries==z['carrier_queries']
    assert len(z['operations'])==z['prior_operations']
    return dict(tag=tag,all_prior_and_carrier_clauses_verified=True,variables=z['variables'],clauses=count,
                prior_clauses=z['prior_clauses'],carriers=len(carriers),queries=len(queries))

def validate_truth(tag,truth):
    z=json.loads((HERE/(tag+'_schema.json')).read_bytes());scan_cnf(HERE/(tag+'.cnf'),truth)
    phys=physical_model(z,truth)
    assert prior_check.stationary(z['rows'],phys['key'],z['parameter'])==phys['inputs']
    return phys

def native(rec):
    tag=rec['tag'];container=rec['container'];state=container['State'];host=container['HostConfig']
    assert not state['Running'] and not state['OOMKilled'] and not rec['external_stop']
    assert host['NanoCpus']==16*10**9 and host['Memory']==32*2**30
    assert container['Image']=='sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06'
    assert container['Config']['Image']==container['Image']
    mounts=container['Mounts'];assert len(mounts)==1 and not mounts[0]['RW']and mounts[0]['Destination']=='/input'
    assert all(p.suffix=='.cnf'for p in(HERE/'inputs').iterdir())
    assert all(opt in rec['args']for opt in ['-c=16','-solver=k','-shr-strat=1','-gshr-strat=-1'])
    assert sha(HERE/(tag+'.log'))==rec['log_sha256']
    log=re.sub(r'\x1b\[[0-9;]*m','',(HERE/(tag+'.log')).read_text())
    assert re.findall(r'^s\s+(SATISFIABLE|UNSATISFIABLE|UNKNOWN)\s*$',log,re.M)[-1]==rec['status']
    z=json.loads((HERE/(tag+'_schema.json')).read_bytes())
    assert sha(HERE/(tag+'.cnf'))==z['cnf_sha256']==sha(HERE/'inputs'/(tag+'.cnf'))
    phys=None
    if rec['status']=='SATISFIABLE':
        truth=parse_model(HERE/(tag+'.log'),z['variables']);phys=validate_truth(tag,truth)
        assert (HERE/(tag+'_returned.bin')).read_bytes()==truth
    stats=re.findall(r'^c\| K(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)',log,re.M)
    summary=dict(tag=tag,status=rec['status'],native_seconds=float(re.search(r'Resolution time:\s*([\d.]+)',log)[1]),
        workers_with_conflicts=sum(int(r[1])>0 for r in stats),conflicts=sum(int(r[1])for r in stats),propagations=sum(int(r[2])for r in stats))
    if tag in ['small','control']:assert summary['workers_with_conflicts']==16
    return summary,phys

def main():
    start=time.perf_counter();result=json.loads((HERE/'result.json').read_bytes());pre=json.loads((HERE/'preflight.json').read_bytes())
    assert result['status']=='TERMINAL' and result['actual_fit']is False
    for report in[result,pre]:
        for path,value in report['hashes'].items():assert sha(ROOT/path)==value,path
    manifest=json.loads((HERE/'manifest.json').read_bytes())
    for path,value in manifest['hashes'].items():assert sha(ROOT/path)==value
    old=ROOT/'experiments/naugam_fixed_origin_s7'
    for a,b in manifest['copies'].items():assert sha(HERE/a)==sha(old/b)
    exacts=[];roots=0
    for case in pre['cases']:
        tag=case['tag'];exacts.append(exact(tag));param=case['fixture']['parameter']
        physical=[]
        for key in itertools.permutations(range(param[0])):
            roots+=1
            if prior_check.stationary(case['fixture']['rows'],key,param)is not None:physical.append(list(key))
        assert physical==case['valid_keys']
        if 'key'in case['fixture']:
            out=validate_truth(tag,(HERE/(tag+'_known.bin')).read_bytes())
            assert out['key']==case['fixture']['key']and out['inputs']==case['fixture']['words']
    assert roots==pre['root_permutations']==16200
    assert pre['cases'][-1]['fixture']['rows']==[[0,1,2,3,4]] and pre['cases'][-1]['carriers']==5
    source=json.loads((HERE/'source_original.json').read_bytes());small=json.loads((HERE/'small_source.json').read_bytes())
    assert source==json.loads((ROOT/'experiments/naugam_two_card_tree/sources.json').read_bytes())[1]
    assert small==json.loads((ROOT/'experiments/naugam_flow29/controls.json').read_bytes())[0]
    for tag,key,words in [('small',small['key'],[w[:87]for w in small['words']]),('control',source['key'],source['inputs'])]:
        exacts.append(exact(tag));phys=validate_truth(tag,(HERE/(tag+'_known.bin')).read_bytes())
        assert phys['key']==key and phys['inputs']==words
        gc.collect()
    smokes=json.loads((HERE/'native_preflight.json').read_bytes())
    for rec in smokes:native(rec)
    outcomes=[]
    for rec in result['outcomes']:
        summary,phys=native(rec);tag=rec['tag'];key=small['key']if tag=='small'else source['key']
        words=[w[:87]for w in small['words']]if tag=='small'else source['inputs']
        keyeq=phys is not None and phys['key']==key;wordeq=phys is not None and phys['inputs']==words
        assert keyeq==rec['key_equal'] and wordeq==rec['heads_equal']
        strict=keyeq and wordeq
        if tag=='small'and phys:
            assert prior_check.stationary(small['full'],phys['key'],[29,12,2,14])==small['words']
            assert rec['reserve_matches']==87
        assert strict==rec['strict_gate_pass'];summary['strict_gate_pass']=strict;outcomes.append(summary)
    if len(outcomes)>1:assert outcomes[0]['strict_gate_pass']
    paths=[HERE/'check.py',HERE/'prior_check.py',HERE/'result.json',HERE/'preflight.json',HERE/'manifest.json']
    paths+=list(HERE.glob('*_known.bin'))+list(HERE.glob('*_native.json'))+list(HERE.glob('*.log'))
    audit=dict(status='PASS',tiny_root_permutations=roots,cases=exacts,outcomes=outcomes,actual_fit=False,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in paths})
    path=HERE/'audit.json'
    if path.exists():assert json.loads(path.read_bytes())==audit
    else:path.write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps(dict(status='PASS',outcomes=outcomes,seconds=time.perf_counter()-start)))
if __name__=='__main__':main()
