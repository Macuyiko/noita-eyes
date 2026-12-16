"""Independent literal-set certificate checker; no search/producer import."""
import copy,gzip,hashlib,itertools,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def fromhex(v,n):
    z=int(v,16);assert 0<=z<1<<n;return frozenset(i for i in range(n) if z>>i&1)
def validate(r,rows,n,cap,progress=False):
    assert r['n']==n and r['cap']==cap and r['limits']=={'tests':20000000,'states':250000,'seconds':60} and 0<=r['tests']<=20000000 and 0<=r['states']<=250000
    times=[[] for _ in range(n)]
    for row in rows:
        for t,c in enumerate(row):assert 0<=c<n;times[c].append(t%n)
    times=[sorted(set(ts)) for ts in times];assert r['times']==times;patterns=[[frozenset((q-t)%n for t in ts) for q in range(n)] for ts in times]
    for c in range(n):assert [fromhex(x,n) for x in r['patterns'][c]]==patterns[c]
    anchor=max(range(n),key=lambda c:(len(times[c]),-c));assert r['anchor']==anchor;initial=(frozenset(set(range(n))-{anchor}),frozenset({0}),patterns[anchor][0]);nodes=r['nodes'];assert len(nodes)<=r['states'];decoded=[]
    for node in nodes:decoded.append((fromhex(node['remaining'],n),fromhex(node['used'],n),fromhex(node['support'],n)))
    def nodecheck(index):
        node=nodes[index];R,U,S=decoded[index];c=node['variable'];assert c in R and anchor not in R and 0 in U and len(U)==n-len(R) and len(S)<=cap and patterns[anchor][0]<=S
        allowed={q:S|patterns[c][q] for q in range(n) if q not in U and len(S|patterns[c][q])<=cap}
        if node['kind']=='empty':assert not allowed and node['children']==[]
        else:
            assert node['kind']=='branch';children=node['children'];assert len(children)==len(allowed) and {q for q,_ in children}==set(allowed)
            for q,child in children:assert isinstance(child,int) and 0<=child<index and decoded[child]==(R-{c},U|{q},allowed[q])
    if r['status']=='UNSAT':
        root=r['root'];assert isinstance(root,int) and 0<=root<len(nodes) and decoded[root]==initial;nodecheck(root)
    elif r['status']=='UNSAT_ANCHOR':assert len(initial[2])>cap and not nodes and r['root'] is None
    elif r['status']=='SAT':
        q=r['q'];S=r['S'];assert sorted(q)==list(range(n)) and q[0]==0 and S==sorted(set(S)) and len(S)<=cap;actual={(q[c]-t)%n for row in rows for t,c in enumerate(row)};assert set(S)==actual and r['root'] is None
    else:
        assert r['status']=='UNKNOWN' and r['root'] is None
        if r['limit']=='TEST_CAP':assert r['tests']==20000000
        elif r['limit']=='STATE_CAP':assert r['states']==250000
        else:assert r['limit']=='TIME_SAFETY' and r['seconds']>=60
    # Validate all completed subproofs, including partial trees on UNKNOWN/SAT.
    for i in range(len(nodes)):
        nodecheck(i)
        if progress and i%50000==0:print(json.dumps({'proof_nodes_checked':i,'total':len(nodes)}),flush=True)
    if r['status']=='UNSAT':
        seen=set();stack=[r['root']]
        while stack:
            i=stack.pop()
            if i in seen:continue
            seen.add(i);stack.extend(child for _,child in nodes[i]['children'])
        assert len(seen)==len(nodes)
    return len(nodes)

def inputs(src):
    for key,path in {'protocol_sha256':P/'PROTOCOL.md','prepare_sha256':P/'prepare.py','search_sha256':P/'search.py','corpus_sha256':ROOT/'data/corpus.json','matched_bundle_sha256':P.parent/'common_clock_probe/inputs.json'}.items():assert src[key]==sha(path)
    actual=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert src['names']==list(actual) and src['lengths']==[len(row) for row in actual.values()] and sum(src['lengths'])==1036;old=json.loads((P.parent/'common_clock_probe/inputs.json').read_text());expected=[];cells=0
    for j,K in enumerate([26,37]):
        p=src['positives'][j];rng=random.Random(166001+j);q=list(range(83));rng.shuffle(q);offset=q[0];q=[(v-offset)%83 for v in q];S=sorted(rng.sample(range(83),K));assert p['q']==q and p['S']==S and p['seed']==166001+j and p['key_sha256']==digest([q,S]);C=sorted(range(83),key=lambda c:q[c])
        for m,length in enumerate(src['lengths']):
            wheel=C[:];row=[];plain=[];last=None
            for _ in range(length):v=rng.choice([v for v in S if wheel[v]!=last]);last=wheel[v];row.append(last);plain.append(v);wheel=wheel[1:]+wheel[:1];cells+=1
            assert row==p['raw'][m] and plain==p['codes'][m]
        expected.append({'name':'plant'+str(K),'rows':p['raw']})
    expected.append({'name':'target','rows':list(actual.values())})
    for j in range(2):expected.append({'name':'matched'+str(j),'rows':list(old['controls'][j]['raw'].values()),'raw_source_sha256':old['controls'][j]['raw_sha256']})
    for j in range(2):
        rename=list(range(83));random.Random(166100+j).shuffle(rename);expected.append({'name':'rename'+str(j),'rows':[[rename[c] for c in row] for row in actual.values()],'rename':rename})
    assert src['datasets']==expected;return cells

def main():
    src=json.loads((P/'inputs.json').read_text());sourcecells=inputs(src);r=json.loads((P/'report.json').read_text());pf=json.loads((P/'preflight.json').read_text());assert r['inputs_sha256']==pf['inputs_sha256']==sha(P/'inputs.json') and r['producer_sha256']==pf['producer_sha256']==sha(P/'run.py') and r['search_sha256']==sha(P/'search.py') and r['preflight_sha256']==sha(P/'preflight.json');assert len(pf['cases'])==len(src['tiny'])==32;tinyproofs=0;oracle_assignments=0
    for c,record in zip(src['tiny'],pf['cases']):
        possible=0
        for q in itertools.permutations(range(c['n'])):
            codes={(q[v]-t)%c['n'] for row in c['rows'] for t,v in enumerate(row)};possible+=len(codes)<=c['cap'];oracle_assignments+=1
        assert possible==record['oracle_count'] and (record['result']['status']=='SAT')==bool(possible);tinyproofs+=validate(record['result'],c['rows'],c['n'],c['cap'])
    assert len(r['records'])==len(src['datasets'])==7;summary=[];totalnodes=0;target_payload=None
    for case,receipt in zip(src['datasets'],r['records']):
        assert case['name']==receipt['name'];path=P/receipt['artifact']['path'];assert sha(path)==receipt['artifact']['sha256']
        with gzip.open(path,'rt',encoding='utf8') as f:result=json.load(f)
        rows=[row[:2*len(row)//3] for row in case['rows']];assert sum(map(len,rows))==688 and result['prefixes']==rows and result['case']==case['name'] and result['inputs_sha256']==sha(P/'inputs.json') and result['search_sha256']==sha(P/'search.py') and result['producer_sha256']==sha(P/'run.py')
        assert all(result[k]==receipt[k] for k in ('status','tests','states','seconds'));assert receipt['closed_nodes']==len(result['nodes']);print(json.dumps({'auditing':case['name'],'status':result['status']}),flush=True);count=validate(result,rows,83,37,True);totalnodes+=count;item={'name':case['name'],'status':result['status'],'verified_closed_nodes':count,'tests_reported':result['tests'],'states_reported':result['states'],'seconds_native':result['seconds'],'artifact_sha256':sha(path)}
        if result['status']=='SAT':
            key=[result['q'],result['S']];item['key_sha256']=digest(key);item['suffix_membership_supported']=sum((result['q'][v]-t)%83 in result['S'] for row in case['rows'] for t,v in enumerate(row) if t>=2*len(row)//3)
            if case['name'].startswith('plant'):
                p=src['positives'][0 if case['name']=='plant26' else 1];item['exact_given_source_key']=result['q']==p['q'] and result['S']==p['S'];item['not_blind_recovery_claim']=True
        if case['name']=='target':target_payload=(result,rows)
        summary.append(item);print(json.dumps(item),flush=True)
    result,rows=target_payload;damages=0
    for mode in range(3):
        bad=copy.deepcopy(result)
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
    assert damages==3
    out={'status':'PASS_EXACT_COMMON_CLOCK_CERTIFICATE_AUDIT','summary':summary,'verified_closed_nodes':totalnodes,'tiny_exhaustive_q_assignments':oracle_assignments,'tiny_closed_proof_nodes':tinyproofs,'source_physical_cells':sourcecells,'damage_cases':damages,'actual_full_symbols':1036,'actual_prefix_symbols':688,'suffix_symbols_not_search_input':348,'inputs_sha256':sha(P/'inputs.json'),'producer_report_sha256':sha(P/'report.json'),'checker_sha256':sha(Path(__file__)),'scope':'Exact SAT witnesses and complete/partial UNSAT DAGs checked by independent literal sets. Only a complete root proof excludes the ordinary-first common-clock arbitrary-q/S<=37 model. UNKNOWN no exclusion; controls not pvalues/independent replications; no historical key/language/meaning or solution.'};(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out),flush=True)
if __name__=='__main__':main()
