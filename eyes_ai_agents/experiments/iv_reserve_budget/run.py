import copy,gzip,hashlib,importlib.util,itertools,json,random
from pathlib import Path
from search import search,capacity
from audit_core import validate,capacity_oracle,capacity_check
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()
LIMITS={'tests':100000000,'states':1000000,'seconds':60}
spec=importlib.util.spec_from_file_location('fixed_codec',ROOT/'experiments/fixed_top_iv/codec.py');codec=importlib.util.module_from_spec(spec);spec.loader.exec_module(codec)

def problem(rows,u,a,n=83):
    streams=[codec.decode(row,u,n) for row in rows];occ={x:[] for x in range(n) if x!=u}
    for raw,s in zip(rows,streams):
        for t,x in enumerate(s[:2*len(raw)//3-1]):occ[x].append(a*t%(n-1))
    labels=sorted(occ,key=lambda x:(-len(set(occ[x])),-len(occ[x]),x));times=[sorted(set(occ[x])) for x in labels]
    return {'head':u,'stride':a,'labels':labels,'times':times,'full_streams_sha256':digest(streams)}

def plant(lengths,seed,a):
    rng=random.Random(seed);C=list(range(83));rng.shuffle(C);S=sorted(rng.sample(range(1,83),30));rows=[];selectors=[]
    for N in lengths:
        h=rng.randrange(83);ss=[rng.choice(S) for _ in range(N-1)];D=C[:];j=D.index(h);D[0],D[j]=D[j],D[0];raw=[h]
        for s in ss:
            raw.append(D[s]);D[0],D[s]=D[s],D[0];old=D[1:];D[1:]=[old[(j-a)%82] for j in range(82)]
        rows.append(raw);selectors.append(ss)
    return {'seed':seed,'stride':a,'C':C,'S':S,'rows':rows,'selectors':selectors,'key_sha256':digest([C,a,S])}

def save(name,result):
    path=P/(name+'.json.gz');assert not path.exists()
    with gzip.GzipFile(filename=str(path),mode='wb',mtime=0) as f:f.write((json.dumps(result,separators=(',',':'))+'\n').encode())
    return {'path':path.name,'sha256':sha(path)}

def main():
    assert not (P/'report.json').exists();oldp=ROOT/'experiments/iv_reserve_bounds';old=json.loads((oldp/'report.json').read_text());audit=json.loads((oldp/'audit.json').read_text());assert audit['status']=='PASS_IV_RESERVE_BOUNDS_AUDIT' and audit['report_sha256']==sha(oldp/'report.json') and audit['checker_sha256']==sha(oldp/'check.py')
    previous=ROOT/'experiments/iv_reserve_domains';pa=json.loads((previous/'audit.json').read_text());assert pa['status']=='PASS_IV_RESERVE_DOMAINS_AUDIT' and pa['report_sha256']==sha(previous/'report.json') and not pa['source_gate_passed']
    assert (P/'search.py').read_bytes()==(previous/'search.py').read_bytes() and (P/'audit_core.py').read_bytes()==(previous/'audit_core.py').read_bytes()
    corpus=json.loads((ROOT/'data/corpus.json').read_text());names=corpus['names'];actual=[corpus['full'][n] for n in names];lengths=list(map(len,actual));assert sum(lengths)==1036 and sha(ROOT/'data/corpus.json')=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    capacity_receipt=hashlib.sha256();capacity_cases=0
    def capacity_test(n,U,S,cap,rr):
        nonlocal capacity_cases
        R=set(range(len(rr)));richness=rr+[0]*(n-len(rr));Ub=sum(1<<j for j in U);Sb=sum(1<<j for j in S);Rb=sum(1<<j for j in R);observed=capacity(richness,Rb,Ub,Sb,n,cap);expected=capacity_oracle(rr,U,S,n,cap);assert observed==expected==capacity_check(richness,R,U,S,n,cap);capacity_receipt.update(json.dumps([n,sorted(U),sorted(S),cap,rr,observed],separators=(',',':')).encode()+b'\n');capacity_cases+=1
    for Ub in range(16):
        U={j for j in range(4) if Ub>>j&1}
        for Sb in range(16):
            S={j for j in range(4) if Sb>>j&1}
            for cap in range(5):
                for rr in itertools.product(range(3),repeat=4-len(U)):capacity_test(4,U,S,cap,list(rr))
    rng=random.Random(185700)
    for i in range(128):
        n=6+2*(i%2);U=set(rng.sample(range(n),rng.randrange(n+1)));S=set(rng.sample(range(n),rng.randrange(n+1)));cap=rng.randrange(n+1);rr=[rng.randrange(n//2+1) for _ in range(n-len(U))];capacity_test(n,U,S,cap,rr)
    assert capacity_cases==20608;print('Capacity oracle PASS',capacity_cases,flush=True)
    rng=random.Random(185900);tiny=[]
    for i in range(48):
        parity=i>=24;n=4+2*(i%3) if parity else 4+i%3;cap=1+i%(n-1);pool=list(range(0,n,2)) if parity else list(range(n));times=[sorted(rng.sample(pool,rng.randrange(len(pool)+1))) for _ in range(n)];tiny.append({'n':n,'cap':cap,'times':times,'parity':parity})
    tiny.append({'n':5,'cap':2,'times':[[0,4],[3,4],[3,4],[0],[0]],'parity':False});tiny.append({'n':10,'cap':2,'times':[[0,8],[6,8],[6,8],[0],[0],[],[],[],[],[]],'parity':True});pre=[]
    for c in tiny:
        n=c['n'];T=c['times'];cap=c['cap'];r=search(T,n,cap,LIMITS,c['parity']);count=sum(len({(q[x]+t)%n for x,ts in enumerate(T) for t in ts})<=cap for q in itertools.permutations(range(n)));assert r['status']!='UNKNOWN' and (r['status']=='SAT')==bool(count);validate(r,T,n,cap,LIMITS,c['parity']);pre.append({'case':c,'oracle_count':count,'result':r})
    budget=[]
    for k in (0,1):
        limits={**LIMITS,'tests':k};T=[[0],[0],[0]];r=search(T,3,2,limits);assert r['status']=='UNKNOWN' and r['limit']=='TEST_CAP';validate(r,T,3,2,limits);budget.append(r)
    damages=0
    for kind in range(3):
        try:
            item=pre[-2] if kind!=1 else next(x for x in pre if x['result']['status']=='SAT');bad=copy.deepcopy(item['result'])
            if kind==0:bad['times'][0]=[]
            elif kind==1:bad['q'][1]=bad['q'][0]
            else:
                node=next(v for v in bad['nodes'] if v['children']);node['children'].pop()
            validate(bad,item['case']['times'],item['case']['n'],item['case']['cap'],LIMITS,item['case']['parity'])
        except AssertionError:damages+=1
        else:raise AssertionError('DAMAGED_CERTIFICATE_ACCEPTED')
    assert damages==3;pf={'cases':pre,'budget_cases':budget,'damages':damages,'capacity_cases':capacity_cases,'capacity_receipt_sha256':capacity_receipt.hexdigest()};(P/'preflight.json').write_text(json.dumps(pf,indent=2)+'\n');print('Preflight PASS:50 exhaustive oracles/budget/damaged certificates',flush=True)
    sources=[plant(lengths,187001,1),plant(lengths,187002,2)];views=[]
    for i,s in enumerate(sources):
        views.append({'name':'source'+str(i),'rows':s['rows'],'head':s['C'][0],'stride':s['stride']});pi=list(range(83));random.Random(187101+i).shuffle(pi);views.append({'name':'source'+str(i)+'_global','rows':[[pi[x] for x in row] for row in s['rows']],'head':pi[s['C'][0]],'stride':s['stride'],'pi':pi})
    controls=json.loads((ROOT/'experiments/finnish_fixed_top/inputs.json').read_text());pi=old['global_permutation'];datasets=[{'name':'actual','rows':actual},{'name':'joint0','rows':controls['controls'][0]['rows']},{'name':'joint1','rows':controls['controls'][1]['rows']},{'name':'global','rows':[[pi[x] for x in row] for row in actual]}]
    src={'sources':sources,'source_views':views,'datasets':datasets,'limits':LIMITS,'bindings':{str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in (ROOT/'data/corpus.json',ROOT/'experiments/fixed_top_iv/codec.py',ROOT/'experiments/finnish_fixed_top/inputs.json',oldp/'report.json',oldp/'audit.json',previous/'report.json',previous/'audit.json',P/'PROTOCOL.md',P/'search.py',P/'run.py',P/'audit_core.py')}};(P/'inputs.json').write_text(json.dumps(src,indent=2)+'\n');records=[];gate=True
    for case in views:
        pr=problem(case['rows'],case['head'],case['stride']);r=search(pr['times'],82,30,LIMITS,case['stride']==2);validate(r,pr['times'],82,30,LIMITS,case['stride']==2);artifact=save(case['name'],{'problem':pr,'search':r});record={'name':case['name'],'status':r['status'],'tests':r['tests'],'states':r['states'],'closed_nodes':len(r['nodes']),'seconds':r['seconds'],'artifact':artifact};records.append(record);print(json.dumps(record),flush=True)
        gate=gate and r['status']=='SAT'
    # The entire prefrozen source panel is retained; gate controls target execution.
    if gate:
        for ds in datasets:
            counts={}
            for a in (1,2):
                for u in range(83):
                    name=ds['name']+'_a'+str(a)+'_u'+str(u);pr=problem(ds['rows'],u,a);r=search(pr['times'],82,30,LIMITS,a==2);artifact=save(name,{'problem':pr,'search':r});record={'name':name,'status':r['status'],'tests':r['tests'],'states':r['states'],'closed_nodes':len(r['nodes']),'seconds':r['seconds'],'artifact':artifact};records.append(record);counts[r['status']]=counts.get(r['status'],0)+1
                    if u%20==0:print(name,counts,flush=True)
            print('Dataset completed',ds['name'],counts,flush=True)
    out={'status':'COMPLETE_N187','source_gate_passed':gate,'source_fits':4,'actual_control_fits':len(records)-4,'unrun':[] if gate else [ds['name'] for ds in datasets],'records':records,'inputs_sha256':sha(P/'inputs.json'),'preflight_sha256':sha(P/'preflight.json')};(P/'report.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='records'}),flush=True)
if __name__=='__main__':main()
