import os,subprocess,sys,time
from common import *
def evaluate(fit,source,mode,prep):
    if not fit or fit['status']!='HEURISTIC_CANDIDATE':return dict(recovery_gate=False,reason='NO_CANDIDATE')
    meta=read(prep['modes'][mode]['model_json']);model=np.load(prep['modes'][mode]['model_npz'],allow_pickle=False);q,p=model['quad_scores'],model['unigrams'];cuts=prep['cuts'];selected=fit['selected'];codes=codec(source['raw_rows'],selected['coefficient']);key=selected['mapping'];decoded=[[key[v] for v in r] for r in codes]
    parts=[[r[:c] for r,c in zip(decoded,cuts)],[r[c:] for r,c in zip(decoded,cuts)]];shapes=[cuts,[n-c for n,c in zip(prep['lengths'],cuts)]]
    baselines=[max(score([[c]*n for n in shape],q,p)['total'] for c in range(len(p))) for shape in shapes]
    result=dict(training_score=score(parts[0],q,p),suffix_score=score(parts[1],q,p),constant_baselines=baselines,frozen_text=dict(zip(NAMES,[''.join(meta['alphabet'][v] for v in r) for r in decoded])),meaning_claim=False)
    assert abs(result['training_score']['total']-selected['training_total'])<1e-6
    if source['kind']=='synthetic':
        good=[sum(a==b for r,t,c in zip(decoded,source['plain'],cuts) for a,b in zip(r[:c] if part==0 else r[c:],t[:c] if part==0 else t[c:])) for part in (0,1)]
        result.update(correct=good,totals=[688,348],coefficient_recovered=selected['coefficient']==source['coefficient'],recovery_gate=good[0]>=.9*688 and good[1]>=.9*348 and result['suffix_score']['total']>baselines[1])
    return result
def execute(mode,name,prep):
    folder=OUT/mode/name;assert not (folder/'result.json').exists();started=time.monotonic();env=os.environ.copy()
    for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:env[key]='1'
    proc=subprocess.Popen([sys.executable,'-X','utf8','-B',str(HERE/'worker.py'),str(folder/'input.json')],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8',env=env)
    save(folder/'process.json',dict(pid=proc.pid,parent_pid=os.getpid(),started=started,parent_deadline=720));print('START',mode,name,proc.pid,flush=True);killed=False;kill=None
    try:stdout,stderr=proc.communicate(timeout=720)
    except subprocess.TimeoutExpired:
        if proc.poll() is None:
            killed=True;r=subprocess.run(['taskkill','/PID',str(proc.pid),'/T','/F'],capture_output=True,text=True);kill=dict(exitcode=r.returncode,stdout=r.stdout,stderr=r.stderr)
        stdout,stderr=proc.communicate()
    (folder/'stdout.txt').write_text(stdout,encoding='utf-8');(folder/'stderr.txt').write_text(stderr,encoding='utf-8')
    fit=json.loads(stdout) if proc.returncode==0 and not killed else None;e=evaluate(fit,read(folder/'source.json'),mode,prep)
    result=dict(mode=mode,case=name,fit=fit,evaluation=e,exitcode=proc.returncode,reaped=proc.poll() is not None,kill_requested=killed,kill_record=kill,elapsed_seconds=time.monotonic()-started,parent_deadline=720,hashes={p.name:sha(p) for p in folder.iterdir() if p.is_file()})
    save(folder/'result.json',result);print('DONE',mode,name,e.get('correct'),fit['selected']['coefficient'] if fit and fit['selected'] else None,round(result['elapsed_seconds'],3),flush=True);return result
def main():
    assert not (OUT/'index.json').exists();prep=read(OUT/'preparation.json')
    for f,h in prep['code'].items():assert sha(HERE/f)==h
    assert sha(HERE/'PROTOCOL.md')==prep['protocol_sha256'] and sha(HERE/'preflight.json')==prep['preflight_sha256']
    save(OUT/'bindings.json',dict(preparation_sha256=sha(OUT/'preparation.json'),run_sha256=sha(HERE/'run.py')))
    results=[execute('en_space',name,prep) for name in ['plant0','plant1']];firstpass=all(r['evaluation']['recovery_gate'] for r in results)
    if firstpass:
        for mode in MODES[1:]:
            for name in ['plant0','plant1']:results.append(execute(mode,name,prep))
    modes={m:dict(admitted=firstpass and len([r for r in results if r['mode']==m])==2 and all(r['evaluation']['recovery_gate'] for r in results if r['mode']==m)) for m in MODES}
    for m in MODES:
        if modes[m]['admitted']:
            for name in ['actual']+[f'control{i}' for i in range(16)]:results.append(execute(m,name,prep))
    margins={}
    for m in MODES:
        if not modes[m]['admitted']:continue
        lookup={r['case']:r['evaluation'] for r in results if r['mode']==m};a=lookup['actual']['suffix_score']['total'];cs=[lookup[f'control{i}']['suffix_score']['total'] for i in range(16)]
        modes[m].update(actual_suffix_per_char=a/348,controls_at_least_actual=sum(v>=a for v in cs),control_suffix_range_per_char=[min(cs)/348,max(cs)/348])
        for name,e in lookup.items():
            if not name.startswith('plant'):margins.setdefault(name,[]).append((e['suffix_score']['total']-e['constant_baselines'][1])/348)
    performed=[r['mode']+'/'+r['case'] for r in results];jobs=[m+'/'+n for m in MODES for n in ['plant0','plant1','actual']+[f'control{i}' for i in range(16)]]
    save(OUT/'index.json',dict(experiment='N123',first_stage_passed=firstpass,modes=modes,performed=performed,unrun=[n for n in jobs if n not in performed],result_hashes={n:sha(OUT/n/'result.json') for n in performed},max_suffix_margin_over_admitted_modes={n:max(v) for n,v in margins.items()},solution_claim=False))
    print('TERMINAL',len(results),'fits',modes,flush=True)
if __name__=='__main__':main()
