"""Independent body-coordinate literal-set proof audit; no search import."""
import copy,gzip,hashlib,itertools,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest();LIMITS={'tests':20000000,'states':250000,'seconds':60}
def bits(v,n):
    x=int(v,16);assert 0<=x<1<<n;return frozenset(k for k in range(n) if x>>k&1)
def validate(r,rows,n,cap,offsets,limits=LIMITS,progress=False):
    assert r['n']==n and r['cap']==cap and r['limits']==limits and 0<=r['tests']<=limits['tests'] and 0<=r['states']<=limits['states'];times=[[] for _ in range(n)]
    for m,row in enumerate(rows):
        for b,c in enumerate(row):assert 0<=c<n;times[c].append((b+offsets[m])%n)
    times=[sorted(set(t)) for t in times];assert times==r['times'];patterns=[[frozenset((rank-b)%n for b in ts) for rank in range(n)] for ts in times]
    for c in range(n):assert [bits(v,n) for v in r['patterns'][c]]==patterns[c]
    anchor=max(range(n),key=lambda c:(len(times[c]),-c));assert anchor==r['anchor'];initial=(frozenset(set(range(n))-{anchor}),frozenset({0}),patterns[anchor][0]);nodes=r['nodes'];assert len(nodes)<=r['states'];decoded=[(bits(x['remaining'],n),bits(x['used'],n),bits(x['support'],n)) for x in nodes]
    def checknode(i):
        x=nodes[i];R,U,S=decoded[i];c=x['variable'];assert c in R and anchor not in R and 0 in U and len(U)==n-len(R) and len(S)<=cap and patterns[anchor][0]<=S;allowed={rank:S|patterns[c][rank] for rank in range(n) if rank not in U and len(S|patterns[c][rank])<=cap}
        if x['kind']=='empty':assert not allowed and x['children']==[]
        else:
            assert x['kind']=='branch' and len(x['children'])==len(allowed) and {rank for rank,_ in x['children']}==set(allowed)
            for rank,child in x['children']:assert isinstance(child,int) and 0<=child<i and decoded[child]==(R-{c},U|{rank},allowed[rank])
    if r['status']=='UNSAT':assert isinstance(r['root'],int) and 0<=r['root']<len(nodes) and decoded[r['root']]==initial;checknode(r['root'])
    elif r['status']=='UNSAT_ANCHOR':assert len(initial[2])>cap and not nodes and r['root'] is None
    elif r['status']=='SAT':
        q=r['q'];S=r['S'];assert sorted(q)==list(range(n)) and q[0]==0 and S==sorted(set(S)) and len(S)<=cap and set(S)=={(q[c]-b-offsets[m])%n for m,row in enumerate(rows) for b,c in enumerate(row)} and r['root'] is None
    else:
        assert r['status']=='UNKNOWN' and r['root'] is None
        if r['limit']=='TEST_CAP':assert r['tests']==limits['tests']
        elif r['limit']=='STATE_CAP':assert r['states']==limits['states']
        else:assert r['limit']=='TIME_SAFETY' and r['seconds']>=limits['seconds']
    for i in range(len(nodes)):
        checknode(i)
        if progress and i%50000==0:print(json.dumps({'proof_nodes_checked':i,'total':len(nodes)}),flush=True)
    if r['status']=='UNSAT':
        seen=set();todo=[r['root']]
        while todo:
            i=todo.pop()
            if i in seen:continue
            seen.add(i);todo.extend(j for _,j in nodes[i]['children'])
        assert len(seen)==len(nodes)
    return len(nodes)

def main():
    from collections import Counter,defaultdict
    src=json.loads((P/'inputs.json').read_text());report=json.loads((P/'report.json').read_text());pf=json.loads((P/'preflight.json').read_text())
    deps={'protocol_sha256':P/'PROTOCOL.md','prepare_sha256':P/'prepare.py','search_sha256':P/'search.py','parent_search_sha256':P.parent/'common_clock_exact/search.py','corpus_sha256':ROOT/'data/corpus.json','mask_sha256':ROOT/'results/conditional_gap.json','zero_proof_sha256':P.parent/'common_clock_body/target.json.gz','zero_audit_sha256':P.parent/'common_clock_body/audit.json'}
    for k,path in deps.items():assert src[k]==sha(path)
    parent=(P.parent/'common_clock_exact/search.py').read_text();expected=parent.replace('def search(rows,n,cap,limits):','def search(rows,n,cap,limits,offsets):').replace('times=[{t%n for row in rows for t,c in enumerate(row) if c==v} for v in range(n)]','assert len(offsets)==len(rows)\n    times=[{(t+offsets[m])%n for m,row in enumerate(rows) for t,c in enumerate(row) if c==v} for v in range(n)]');assert expected==(P/'search.py').read_text()
    actual=json.loads((ROOT/'data/corpus.json').read_text())['full'];rows=list(actual.values());lengths=list(map(len,rows));headers=[r[0] for r in rows];H=set(headers);assert src['names']==list(actual) and src['lengths']==lengths and src['headers']==headers and sum(lengths)==1036 and sum(2*n//3-1 for n in lengths)==679 and src['limits']==LIMITS and src['global_closed_nodes_safety']==10000000
    rng=random.Random(168100);remaining=[v for v in range(83) if v not in H];rename=list(range(83))
    for a,b in zip(remaining,rng.sample(remaining,len(remaining))):rename[a]=b
    expected=[{'name':'target','rows':rows},{'name':'global','rows':[[rename[c] for c in row] for row in rows],'rename':rename}]
    masks=json.loads((ROOT/'results/conditional_gap.json').read_text())['mask_fixed_indices'];rng=random.Random(int.from_bytes(hashlib.sha256(b'N168|matched|0').digest()[:4],'big')&0x7fffffff);matched=[];perms={};globalmap={};nonglobal=False
    for name,row in actual.items():
        cut=2*len(row)//3;A=Counter(row[:cut]);B=Counter(row[cut:]);fixed=H|{row[t] for t in masks[name]};groups=defaultdict(list);mapping=list(range(83))
        for v in range(83):
            if v not in fixed:groups[(A[v],B[v])].append(v)
        for key,members in sorted(groups.items()):
            for v,w in zip(members,rng.sample(members,len(members))):mapping[v]=w
        out=[mapping[v] for v in row];assert sorted(mapping)==list(range(83)) and out[0]==row[0] and Counter(out[:cut])==A and Counter(out[1:cut])==Counter(row[1:cut]) and Counter(out[cut:])==B and all(out[t]==row[t] for t in masks[name]) and all(a!=b for a,b in zip(out,out[1:]))
        for v in set(row):
            if v in globalmap and globalmap[v]!=mapping[v]:nonglobal=True
            globalmap[v]=mapping[v]
        matched.append(out);perms[name]=mapping
    assert nonglobal;changed=sum(a!=b for row,out in zip(rows,matched) for a,b in zip(row,out));expected.append({'name':'matched','rows':matched,'permutations':perms,'changed_cells':changed});assert expected==src['datasets']
    physical=0
    for j,(K,k) in enumerate([(26,7),(37,31)]):
        p=src['positives'][j];rng=random.Random(168001+j);q=list(range(83));rng.shuffle(q);q=[(v-q[0])%83 for v in q];S=sorted(rng.sample(range(83),K));hs=rng.sample(list(range(83)),9);beta=[k*(h-hs[0])%83 for h in hs];assert p['seed']==168001+j and p['coefficient']==k and p['q']==q and p['S']==S and p['headers']==hs and p['beta']==beta and p['key_sha256']==digest([q,S,k]);C=sorted(range(83),key=lambda c:q[c])
        for m,n in enumerate(lengths):
            wheel=C[beta[m]:]+C[:beta[m]];out=[hs[m]];plain=[];last=None
            for b in range(n-1):
                code=rng.choice([v for v in S if wheel[v]!=last]);last=wheel[code];out.append(last);plain.append(code);assert (q[last]-b-beta[m])%83==code;wheel=wheel[1:]+wheel[:1];physical+=1
            assert out==p['rows'][m] and plain==p['body_codes'][m]
    assert report['inputs_sha256']==pf['inputs_sha256']==sha(P/'inputs.json') and report['producer_sha256']==pf['producer_sha256']==sha(P/'run.py') and report['preflight_sha256']==sha(P/'preflight.json');assert len(src['tiny'])==len(pf['cases'])==33;oracles=0;tiny_nodes=0
    for c,p in zip(src['tiny'],pf['cases']):
        assert c['offsets']==[c['coefficient']*(h-c['headers'][0])%c['n'] for h in c['headers']];count=0
        for q in itertools.permutations(range(c['n'])):count+=len({(q[v]-t-c['offsets'][m])%c['n'] for m,row in enumerate(c['rows']) for t,v in enumerate(row)})<=c['cap'];oracles+=1
        assert count==p['oracle_count'] and p['result']['status']!='UNKNOWN' and (p['result']['status']=='SAT')==bool(count);tiny_nodes+=validate(p['result'],c['rows'],c['n'],c['cap'],c['offsets'])
        if c.get('adversarial'):assert p['result']['status']=='UNSAT' and any(x['kind']=='branch' for x in p['result']['nodes'])
    with gzip.open(deps['zero_proof_sha256'],'rt',encoding='utf8') as f:zero=json.load(f)
    body=[r[1:2*len(r)//3] for r in rows];assert zero['body_prefixes']==body and zero['status']=='UNSAT';zero_nodes=validate(zero,body,83,37,[0]*9,{'tests':60000000,'states':750000,'seconds':90});print(json.dumps({'zero_coefficient_rechecked_nodes':zero_nodes}),flush=True)
    completed=report['completed_coefficients'];assert completed==list(range(1,len(completed)+1)) and report['unrun_coefficients']==list(range(len(completed)+1,83)) and len(report['records'])==2+3*len(completed);summary=[];total=0;target=None
    cases=[('plant'+str(j),p['rows'],p['coefficient']) for j,p in enumerate(src['positives'])]+[(d['name']+'_k'+str(k),d['rows'],k) for k in completed for d in src['datasets']]
    for (name,full,k),receipt in zip(cases,report['records']):
        assert receipt['name']==name and receipt['coefficient']==k;path=P/receipt['artifact']['path'];assert path.name==name+'.json.gz' and sha(path)==receipt['artifact']['sha256']
        with gzip.open(path,'rt',encoding='utf8') as f:r=json.load(f)
        hs=[row[0] for row in full];offsets=[k*(h-hs[0])%83 for h in hs];prefix=[row[1:2*len(row)//3] for row in full];assert r['case']==name and r['coefficient']==k and r['offsets']==offsets and r['body_prefixes']==prefix and r['inputs_sha256']==sha(P/'inputs.json') and r['search_sha256']==src['search_sha256'] and r['producer_sha256']==sha(P/'run.py')
        direct=[sorted({(t-1+k*(row[0]-full[0][0]))%83 for row in full for t,c in enumerate(row) if 1<=t<2*len(row)//3 and c==v}) for v in range(83)];assert direct==r['times'];assert all(r[key]==receipt[key] for key in ('status','tests','states','seconds')) and receipt['closed_nodes']==len(r['nodes']) and receipt['limit']==r.get('limit');nodes=validate(r,prefix,83,37,offsets);item={'name':name,'coefficient':k,'status':r['status'],'verified_closed_nodes':nodes,'artifact_sha256':sha(path)}
        if name.startswith('plant'):
            assert r['status']=='SAT';truth=src['positives'][int(name[-1])];item['exact_given_source_key']=r['q']==truth['q'] and r['S']==truth['S']
        else:total+=nodes
        if r['status']=='SAT':item['key_sha256']=digest([r['q'],r['S'],k]);item['suffix_supported']=sum((r['q'][c]-(t-1)-offsets[m])%83 in r['S'] for m,row in enumerate(full) for t,c in enumerate(row) if t>=2*len(row)//3)
        if name=='target_k1':target=(r,prefix,offsets)
        summary.append(item)
        if name.startswith('plant') or name=='matched_k82':print(json.dumps(item),flush=True)
    assert report['global_closed_nodes']==total
    if len(completed)<82:assert report['stop']=='GLOBAL_CLOSED_NODE_SAFETY' and total>=src['global_closed_nodes_safety']
    else:assert report['stop'] is None
    assert total<10750000
    r,prefix,offsets=target;damages=0
    for mode in range(3):
        bad=copy.deepcopy(r);bad_offsets=offsets[:]
        if mode==0:bad_offsets[1]=(bad_offsets[1]+1)%83
        elif mode==1:bad['patterns'][0][0]=hex(int(bad['patterns'][0][0],16)^1)
        elif bad['status']=='UNSAT':
            node=bad['nodes'][bad['root']]
            if node['kind']=='branch':node['children'].pop()
            else:node['variable']=bad['anchor']
        elif bad['status']=='SAT':bad['q'][1]=bad['q'][0]
        else:bad['status']='UNSAT';bad['root']=None
        try:validate(bad,prefix,83,37,bad_offsets)
        except AssertionError:damages+=1
    assert damages==3;excluded={d['name']:([0] if d['name']=='target' else [])+[x['coefficient'] for x in summary if x['name'].startswith(d['name']+'_k') and x['status'] in ('UNSAT','UNSAT_ANCHOR')] for d in src['datasets']};whole=excluded['target']==list(range(83));out={'status':'PASS_HEADER_AFFINE_CERTIFICATE_AUDIT','summary':summary,'certified_coefficients':excluded,'whole_target_family_excluded':whole,'verified_nonzero_closed_nodes':total,'verified_zero_closed_nodes':zero_nodes,'tiny_exhaustive_q_assignments':oracles,'tiny_closed_nodes':tiny_nodes,'source_body_physical_cells':physical,'matched_changed_cells':changed,'damage_cases':damages,'full_actual_symbols_loaded':1036,'body_prefix_cells':679,'suffix_cells_not_search_input':348,'coordinates':'full[1:floor(2*n/3)); body b=fullpos-1; tau=b+k*(header-header0) mod83','inputs_sha256':sha(P/'inputs.json'),'report_sha256':sha(P/'report.json'),'checker_sha256':sha(Path(__file__)),'scope':'Only canonical numeric header-affine nonzero linear bodyclock arbitrary shared q83/S<=37. Complete certificates only; no arbitrary header maps, independent phases, variable clocks, larger supports, language or historical solution. Actual data previously exposed.'};(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k not in ('summary','certified_coefficients')}),flush=True)

if __name__=='__main__':main()
