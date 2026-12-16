import json,random,re,time
from encode import HERE,ROOT,sha,digest
import optional_check as audit_core
import prior_check
from oracle import scan_cnf,physical_model

def regenerate(actual,param,seed):
    p,d,s,k=param;boards=[list(range(p))for _ in actual];root=[None]*p;origins={};words=[[]for _ in actual];records=[]
    for i,row in enumerate(actual):
        root[i]=row[0];origins[row[0]]=i;words[i].append(i)
        boards[i][i],boards[i][(i+d)%p]=boards[i][(i+d)%p],boards[i][i]
    for t in range(1,6):
        for code in sorted({row[t]for row in actual}):
            group=[i for i,row in enumerate(actual)if row[t]==code]
            if code not in origins:
                options=[]
                for h in range(k):
                    slot=(h-t*s)%p;tokens=[boards[i][slot]for i in group]
                    if len(set(tokens))==1 and root[tokens[0]]is None:options.append((h,tokens[0]))
                assert options;h,token=options[0];root[token]=code;origins[code]=token;heads=[h]*len(group)
            else:heads=[(boards[i].index(origins[code])+t*s)%p for i in group]
            records.append(dict(raw=t,code=code,panels=group,heads=heads,origin=origins[code]))
            for i,h in zip(group,heads):
                assert h<k;words[i].append(h);x=(h-t*s)%p;y=(x+d)%p;boards[i][x],boards[i][y]=boards[i][y],boards[i][x]
    rng=random.Random(seed);left=sorted(set(range(p))-{c for c in root if c is not None});rng.shuffle(left)
    for q,c in zip([q for q,c in enumerate(root)if c is None],left):root[q]=c
    for i,row in enumerate(actual):words[i]+=[rng.randrange(k)for _ in range(len(row)-6)]
    return root,words,records

def main():
    start=time.perf_counter();result=json.loads((HERE/'result.json').read_bytes());assert result['status']=='TERMINAL'
    manifest=json.loads((HERE/'manifest.json').read_bytes());pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS'
    for obj in [result,manifest,pre]:
        for path,value in obj['hashes'].items():assert sha(ROOT/path)==value,path
    prior=ROOT/'experiments/naugam_core_s13'
    for name in manifest['copied']:assert sha(HERE/name)==sha(prior/name)
    assert sha(HERE/'audit_core.py')==sha(prior/'check.py')
    prioraudit=json.loads((prior/'audit.json').read_bytes());assert prioraudit['status']=='PASS'
    assert prioraudit['root_permutations']==31440 and prioraudit['pure_head_arrays']==512
    assert next(r for r in prioraudit['outcomes']if r['tag']=='control')['key_equal']
    coverage=json.loads((prior/'coverage.json').read_bytes());batch=[dict(d=27,s=14),dict(d=26,s=15)]
    assert manifest['batch']==result['batch']==batch==coverage['remaining_order'][:2]
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());actual=[raw['full'][name]for name in raw['names']];assert sum(map(len,actual))==1036
    sources={};exacts=[];known=[]
    for j,param in enumerate(batch):
        s=param['s'];source=json.loads((HERE/f's{s}_source.json').read_bytes());sources[s]=source
        parameter=[83,param['d'],s,41];assert source['parameter']==parameter and source['seed']==891000+j
        key,words,records=regenerate(actual,parameter,891000+j)
        assert key==source['key']and words==source['words']and records==source['construction']
        assert {c for row in source['rows']for c in row}==set(range(83))
        assert all(row[:6]==target[:6]for row,target in zip(source['rows'],actual))
        assert prior_check.stationary(source['rows'],key,parameter)==words
        assert manifest['source_hashes'][str(s)]==dict(key=digest(key),words=digest(words),rows=digest(source['rows']))
        for kind in ['actual','control']:
            tag=f's{s}_{kind}';exacts.append(audit_core.exact(tag));z=json.loads((HERE/(tag+'_schema.json')).read_bytes())
            assert z['parameter']==parameter and z['rows']==(actual if kind=='actual'else source['rows'])
            assert len(z['states'])==1037 and sum(map(len,z['rows']))==1036
        tag=f's{s}_control';z=json.loads((HERE/(tag+'_schema.json')).read_bytes());truth=(HERE/(tag+'_known.bin')).read_bytes()
        scan_cnf(HERE/(tag+'.cnf'),truth);phys=physical_model(z,truth);assert phys['key']==key and phys['inputs']==words
        known.append(dict(s=s,clauses=z['clauses'],states=phys['states_checked'],source_key_sha256=digest(key)))
        a=json.loads((HERE/f's{s}_actual_schema.json').read_bytes());assert a['paths']==z['paths']
        assert audit_core.extract(a['rows'])==audit_core.extract(z['rows'])
    for rec in json.loads((HERE/'native_preflight.json').read_bytes()):prior_check.native(rec)
    reports=[]
    for rec in result['outcomes']:
        native=rec['native'];summary,physical=prior_check.native(native);s=rec['parameter']['s']
        assert summary['workers_with_conflicts']==16 and summary['propagations']>0
        text=re.sub(r'\x1b\[[0-9;]*m','',(HERE/(native['tag']+'.log')).read_text())
        ids=re.findall(r'^c\| K(\d+)\s*\|',text,re.M);assert sorted(map(int,ids))==list(range(16))
        summary.update(kind=rec['kind'],parameter=rec['parameter'])
        if rec['kind']=='control'and physical is not None:
            summary.update(key_equal=physical['key']==sources[s]['key'],heads_equal=physical['inputs']==sources[s]['words'])
            assert summary['key_equal']==native['key_equal']and summary['heads_equal']==native['heads_equal']
        if rec['kind']=='control':assert summary['status']!='UNSATISFIABLE'
        reports.append(summary)
    tested=sorted({r['parameter']['s']for r in reports});assert tested in [[14],[14,15]]
    assert all(sum(r['parameter']['s']==s for r in reports)==2 for s in tested)
    if tested==[14]:assert any(r['kind']=='actual'and r['status']=='SATISFIABLE'for r in reports)
    paths=[HERE/name for name in ['check.py','result.json','manifest.json','preflight.json']]
    paths+=list(HERE.glob('*_known.bin'))+list(HERE.glob('*.log'))+list(HERE.glob('*_native.json'))
    audit=dict(status='PASS',semantic_checks_reused=dict(tiny_roots=31440,head_arrays=512),known_certificates=known,
        exact_new_clauses=exacts,outcomes=reports,tested_s=tested,actual_cells=1036,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in paths})
    path=HERE/'audit.json'
    if path.exists():assert json.loads(path.read_bytes())==audit
    else:path.write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps(dict(status='PASS',outcomes=reports,seconds=time.perf_counter()-start)))
if __name__=='__main__':main()
