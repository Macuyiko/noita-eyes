"""Independent body-coordinate literal-set proof audit; no search import."""
import copy,gzip,hashlib,itertools,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest();LIMITS={'tests':60000000,'states':750000,'seconds':90}
def bits(v,n):
    x=int(v,16);assert 0<=x<1<<n;return frozenset(k for k in range(n) if x>>k&1)
def validate(r,rows,n,cap,progress=False):
    assert r['n']==n and r['cap']==cap and r['limits']==LIMITS and 0<=r['tests']<=LIMITS['tests'] and 0<=r['states']<=LIMITS['states'];times=[[] for _ in range(n)]
    for row in rows:
        for b,c in enumerate(row):assert 0<=c<n;times[c].append(b%n)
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
        q=r['q'];S=r['S'];assert sorted(q)==list(range(n)) and q[0]==0 and S==sorted(set(S)) and len(S)<=cap and set(S)=={(q[c]-b)%n for row in rows for b,c in enumerate(row)} and r['root'] is None
    else:
        assert r['status']=='UNKNOWN' and r['root'] is None
        if r['limit']=='TEST_CAP':assert r['tests']==LIMITS['tests']
        elif r['limit']=='STATE_CAP':assert r['states']==LIMITS['states']
        else:assert r['limit']=='TIME_SAFETY' and r['seconds']>=LIMITS['seconds']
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
def inputs(src):
    for key,path in {'protocol_sha256':P/'PROTOCOL.md','prepare_sha256':P/'prepare.py','search_helper_sha256':P.parent/'common_clock_exact/search.py','corpus_sha256':ROOT/'data/corpus.json','matched_bundle_sha256':P.parent/'common_clock_probe/inputs.json','ordinary_first_audit_sha256':P.parent/'common_clock_exact/audit.json'}.items():assert src[key]==sha(path)
    actual=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert src['names']==list(actual) and src['lengths']==[len(row) for row in actual.values()] and sum(src['lengths'])==1036 and sum(2*n//3-1 for n in src['lengths'])==679 and sum(n-1 for n in src['lengths'])==1027;assert src['coordinates']=='full[1:floor(2*n/3)); internal b=fullpos-1' and src['limits']==LIMITS
    expected=[];cells=0
    for j,K in enumerate([26,37]):
        p=src['positives'][j];rng=random.Random(167001+j);q=list(range(83));rng.shuffle(q);offset=q[0];q=[(v-offset)%83 for v in q];S=sorted(rng.sample(range(83),K));assert p['q']==q and p['S']==S and p['seed']==167001+j and p['key_sha256']==digest([q,S]);C=sorted(range(83),key=lambda c:q[c])
        for m,length in enumerate(src['lengths']):
            header=rng.randrange(83);wheel=C[:];row=[header];plain=[];last=None
            for _ in range(length-1):v=rng.choice([v for v in S if wheel[v]!=last]);last=wheel[v];row.append(last);plain.append(v);wheel=wheel[1:]+wheel[:1];cells+=1
            assert row==p['raw'][m] and plain==p['body_codes'][m]
        expected.append({'name':'plant'+str(K),'rows':p['raw']})
    expected.append({'name':'target','rows':list(actual.values())});old=json.loads((P.parent/'common_clock_probe/inputs.json').read_text())
    for j in range(2):expected.append({'name':'matched'+str(j),'rows':list(old['controls'][j]['raw'].values()),'raw_source_sha256':old['controls'][j]['raw_sha256']})
    for j in range(2):
        rename=list(range(83));random.Random(167100+j).shuffle(rename);expected.append({'name':'rename'+str(j),'rows':[[rename[c] for c in row] for row in actual.values()],'rename':rename})
    assert expected==src['datasets'];return cells
def main():
    src=json.loads((P/'inputs.json').read_text());sourcecells=inputs(src);report=json.loads((P/'report.json').read_text());pf=json.loads((P/'preflight.json').read_text());assert report['inputs_sha256']==pf['inputs_sha256']==sha(P/'inputs.json') and report['producer_sha256']==pf['producer_sha256']==sha(P/'run.py') and report['preflight_sha256']==sha(P/'preflight.json');assert len(pf['cases'])==len(src['tiny'])==33;oracles=0;tinyproofs=0
    for c,p in zip(src['tiny'],pf['cases']):
        count=0
        for q in itertools.permutations(range(c['n'])):count+=len({(q[v]-t)%c['n'] for row in c['rows'] for t,v in enumerate(row)})<=c['cap'];oracles+=1
        assert count==p['oracle_count'] and (p['result']['status']=='SAT')==bool(count);tinyproofs+=validate(p['result'],c['rows'],c['n'],c['cap'])
        if c.get('adversarial_injective'):assert p['result']['status']=='UNSAT' and any(x['kind']=='branch' for x in p['result']['nodes'])
    assert len(report['records'])==len(src['datasets'])==7;summary=[];total=0;target=None
    for case,receipt in zip(src['datasets'],report['records']):
        assert case['name']==receipt['name'];path=P/receipt['artifact']['path'];assert sha(path)==receipt['artifact']['sha256']
        with gzip.open(path,'rt',encoding='utf8') as f:r=json.load(f)
        rows=[row[1:2*len(row)//3] for row in case['rows']];assert sum(map(len,rows))==679 and r['body_prefixes']==rows and r['coordinates']==src['coordinates'] and r['case']==case['name'] and r['inputs_sha256']==sha(P/'inputs.json') and r['search_helper_sha256']==src['search_helper_sha256'] and r['producer_sha256']==sha(P/'run.py')
        # Independent full-position conversion, not just slicing agreement.
        direct=[sorted({(t-1)%83 for row in case['rows'] for t,v in enumerate(row) if 1<=t<2*len(row)//3 and v==c}) for c in range(83)];assert direct==r['times'];assert all(r[k]==receipt[k] for k in ('status','tests','states','seconds')) and receipt['closed_nodes']==len(r['nodes']);print(json.dumps({'auditing':case['name'],'status':r['status']}),flush=True);count=validate(r,rows,83,37,True);total+=count;item={'name':case['name'],'status':r['status'],'verified_closed_nodes':count,'tests_reported':r['tests'],'states_reported':r['states'],'seconds_native':r['seconds'],'artifact_sha256':sha(path)}
        if r['status']=='SAT':
            item['key_sha256']=digest([r['q'],r['S']]);item['suffix_supported']=sum((r['q'][c]-(t-1))%83 in r['S'] for row in case['rows'] for t,c in enumerate(row) if t>=2*len(row)//3)
            if case['name'].startswith('plant'):
                truth=src['positives'][0 if case['name']=='plant26' else 1];item['exact_given_source_key']=r['q']==truth['q'] and r['S']==truth['S'];item['not_blind_recovery_claim']=True
        if case['name']=='target':target=(r,rows)
        summary.append(item);print(json.dumps(item),flush=True)
    r,rows=target;damages=0
    for mode in range(3):
        bad=copy.deepcopy(r)
        if mode==0:bad['times'][0].append(82)
        elif mode==1:bad['patterns'][0][0]=hex(int(bad['patterns'][0][0],16)^1)
        elif bad['status']=='UNSAT':
            root=bad['nodes'][bad['root']]
            if root['kind']=='branch':root['children'].pop()
            else:root['variable']=bad['anchor']
        elif bad['status']=='SAT':bad['q'][1]=bad['q'][0]
        else:bad['status']='UNSAT';bad['root']=None
        try:validate(bad,rows,83,37)
        except AssertionError:damages+=1
    assert damages==3;out={'status':'PASS_BODY_CLOCK_CERTIFICATE_AUDIT','summary':summary,'verified_closed_nodes':total,'tiny_exhaustive_q_assignments':oracles,'tiny_closed_proof_nodes':tinyproofs,'fresh_source_body_physical_cells':sourcecells,'damage_cases':damages,'full_actual_symbols_loaded':1036,'explicitly_omitted_first_cells':9,'body_model_total':1027,'body_prefix_search_cells':679,'suffix_cells_not_search_input':348,'coordinates':src['coordinates'],'inputs_sha256':sha(P/'inputs.json'),'producer_report_sha256':sha(P/'report.json'),'checker_sha256':sha(Path(__file__)),'scope':'Only complete root excludes common-clock arbitraryq/S<=37 with firstcell outsidecipher and identical bodyreset. Combine with ordinary-first case, not header-driven independent phases/variableclocks/othercodes. UNKNOWN no exclusion; control/proof nodes not independent replications; no historical key/language/meaning or solution.'};(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out),flush=True)
if __name__=='__main__':main()
