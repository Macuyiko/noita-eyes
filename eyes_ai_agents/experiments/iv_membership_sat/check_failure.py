"""Audit the preserved failed runtime attempt, without executing native code."""
import hashlib,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()

def verify_receipt(r,src):
    name=r['name'];assert r['job_sha256']==src['jobs'][name]['sha256'] and r['elapsed']>=0
    if name=='zero':assert r['status']=='UNKNOWN_ZERO_BUDGET' and not r['launched'] and not r['reaped'];return
    assert r['launched'] and r['reaped'] and r['returncode']==1 and r['end_monotonic']>=r['after_launch_monotonic']>=r['start_monotonic'] and abs(r['elapsed']-(r['end_monotonic']-r['start_monotonic']))<1e-8 and abs(r['communicate_timeout']-max(0,r['requested_seconds']-(r['after_launch_monotonic']-r['start_monotonic'])))<1e-8
    for k in ('stdout','stderr'):assert sha(P/r[k])==r[k+'_sha256']
    ev=[json.loads(x) for x in (P/r['stdout']).read_text().splitlines()];assert ev[0]['event']=='WORKER_ENTER' and ev[0]['job_sha256']==r['job_sha256'] and ev[0]['runtime']==src['runtime'] and not any(e['event']=='END' for e in ev)
    if name=='spin':assert r['status']=='UNKNOWN_TIMEOUT' and r['killed'] and r['requested_seconds']==1 and r['elapsed']>=1
    else:
        assert r['status']=='UNKNOWN_NONZERO_EXIT' and not r['killed'] and 'TypeError: event() got multiple values for argument' in (P/r['stderr']).read_text() and not any(e['event'] in ('CNF_DONE','SOLVE_ENTER') for e in ev)
        if name=='batch':assert any(e['event']=='BOOLEAN_BATCH_DONE' and e['count']==64 for e in ev)

def main():
    s=json.loads((P/'inputs.json').read_text());r=json.loads((P/'report.json').read_text());pre=json.loads((P/'preflight.json').read_text());assert r['status']=='COMPLETE_N190' and not r['runtime_gate_passed'] and not r['source_gate_passed'] and not r['records'] and r['producer_sha256']==sha(P/'run.py') and r['inputs_sha256']==sha(P/'inputs.json') and r['preflight_sha256']==sha(P/'preflight.json')
    for path,h in s['bindings'].items():assert sha(ROOT/path)==h
    for path,h in s['runtime'].items():assert sha(Path(path))==h
    for name,j in s['jobs'].items():assert sha(P/j['path'])==j['sha256'] and not (P/(name+'.result.json')).exists()
    assert [x['name'] for x in pre['records']]==['zero','spin','php','batch'] and [x['gate_passed'] for x in pre['records']]==[True,True,False,False]
    for item in pre['records']:verify_receipt(item,s)
    assert r['unrun']==[x['name'] for x in s['source_views']+s['datasets']]
    d=json.loads((ROOT/'data/corpus.json').read_text());actual=[d['full'][name] for name in d['names']];lengths=list(map(len,actual));assert sum(lengths)==1036;views=[];sourcecells=0
    for i,p in enumerate(s['sources']):
        rng=random.Random(190001+i);C=list(range(83));rng.shuffle(C);R=list(range(82));rng.shuffle(R);S=sorted(rng.sample(range(82),30));u=C[0];G=[u if x==u else C[1+R[C.index(x)-1]] for x in range(83)];A=sorted(C[j+1] for j in S);assert p['seed']==190001+i and p['C']==C and p['R']==R and p['S']==S and p['u']==u and p['G']==G and p['A']==A and p['key_sha256']==digest([C,R,S])
        for N,raw,selected in zip(lengths,p['rows'],p['selected']):
            h=rng.randrange(83);ss=[rng.choice(S) for _ in range(N-1)];assert ss==selected;pos={x:j for j,x in enumerate(C)};pos[u],pos[h]=pos[h],0;out=[h]
            for j in ss:
                old=next(x for x,v in pos.items() if v==0);new=next(x for x,v in pos.items() if v==j+1);out.append(new);pos[old],pos[new]=j+1,0
                for x in pos:
                    if pos[x]>0:pos[x]=1+R[pos[x]-1]
            assert out==raw;sourcecells+=len(ss)
        views.append({'name':'source'+str(i),'rows':p['rows']});pi=list(range(83));random.Random(190101+i).shuffle(pi);views.append({'name':'source'+str(i)+'_global','rows':[[pi[x] for x in row] for row in p['rows']],'pi':pi})
    assert views==s['source_views']
    for v in views+s['datasets']:
        job=json.loads((P/s['jobs'][v['name']]['path']).read_text());assert job=={'mode':'cipher','name':v['name'],'n':83,'cap':30,'rows':[row[:2*len(row)//3] for row in v['rows']]} and sum(len(row)-1 for row in job['rows'])==679
    for v in s['datasets']:
        if v['name']=='actual':assert v['rows']==actual
    damages=0
    for change in ('status','reaped'):
        bad=dict(pre['records'][1]);bad[change]='SAT' if change=='status' else False
        try:verify_receipt(bad,s)
        except AssertionError:damages+=1
        else:raise AssertionError('DAMAGED_PROCESS_RECEIPT_ACCEPTED')
    out={'status':'PASS_N190_PRESERVED_RUNTIME_FAILURE_AUDIT','runtime_gate_passed':False,'full_source_fits':0,'actual_control_fits':0,'native_boolean_calls_reached':64,'accepted_native_boolean_results':0,'native_cipher_solve_calls':0,'source_cells_checked':sourcecells,'damage_cases':damages,'cause':'Python logging event(name,**kw) conflicts with metadata name before PHP/tiny solve; not a native solver failure. Original files unchanged.','report_sha256':sha(P/'report.json'),'inputs_sha256':sha(P/'inputs.json'),'checker_sha256':sha(P/'check_failure.py')};(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
