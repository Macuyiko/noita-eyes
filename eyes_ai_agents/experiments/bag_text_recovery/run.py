import hashlib,importlib.util,json,subprocess,sys
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT))
from experiments.homophonic_language.language import build_model,score_segments,windows,digest
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
bag=module('bag',P.parent/'bag_partition/check.py');solver=module('solver',P.parent/'bag_partition/solve.py')
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def evaluate(fit,full,plain,model,names):
    if fit['status']!='COMPLETE':return {'passed':False,'status':'UNKNOWN'}
    F=fit['mapping'];train=[[F[v] for v in row[:2*len(row)//3]] for row in full];suffix=[[F[v] for v in row[2*len(row)//3:]] for row in full];pools=[[v for v in range(83) if F[v]==c] for c in range(26)];pools=[p for p in pools if p];phases=[bag.phase_sets([row[:2*len(row)//3] for row in full],set(p)) for p in pools];assert all(all(x) for x in phases);mechanical=bag.suffix({'pools':pools,'prefix_phases':phases},full,0,names)
    out={'training_score':score_segments(train,model),'suffix_score':score_segments(suffix,model),'bag':mechanical,'frozen_text':{name:''.join(model['alphabet'][F[v]] for v in row) for name,row in zip(names,full)},'key_sha256':digest([F,mechanical['selected_prefix_phases']]),'prefix_raw_coverage':len({v for row in full for v in row[:2*len(row)//3]})}
    surviving=[bag.phase_sets(full,set(pool)) for pool in pools]
    assert all(set(fs)<=set(ps) for p,f in zip(phases,surviving) for ps,fs in zip(p,f))
    out['phase_domains']={'prefix':phases,'surviving_suffix':surviving,'nonempty_full_encoder_domains':all(all(m) for m in surviving),'frozen_domain_key_sha256':digest([F,pools,phases])}
    out['decoder_key_sha256']=digest(F)
    if plain is not None:
        a=sum(F[v]==c for row,text in zip(full,plain) for t,(v,c) in enumerate(zip(row,text)) if t<2*len(row)//3);b=sum(F[v]==c for row,text in zip(full,plain) for t,(v,c) in enumerate(zip(row,text)) if t>=2*len(row)//3);out.update(train_correct=a,suffix_correct=b,passed=a/688>=.9 and b/348>=.9,oracle_training_score=score_segments([row[:2*len(row)//3] for row in plain],model))
    return out
def main():
    assert not (P/'report.json').exists();s=json.loads((P/'inputs.json').read_text());pre=json.loads((P/'preflight_audit.json').read_text());assert pre['status']=='PASS_PREFIT_BAG_LANGUAGE_AUDIT' and pre['inputs_sha256']==sha(P/'inputs.json')
    for name,h in pre['code'].items():assert sha(P/name)==h
    assert pre['control_source_sha256']==sha(P.parent/'common_clock_probe/inputs.json')
    model=build_model('en_letters');records=[];gate=True;unrun=[]
    def execute(case):
        name=case['name'];job={'name':name,'input_npz':case['input_npz'],'input_sha256':case['input_sha256'],'pools':case['partition']['pools'],'model_sha256':s['model']['npz_sha256'],'output':name+'_fit.json','bindings':{name:sha(P/name) for name in ('engine.py','worker.py')}};jobpath=P/(name+'_job.json');assert not jobpath.exists();jobpath.write_text(json.dumps(job,indent=2)+'\n');subprocess.run([sys.executable,'-X','utf8','-B',str(P/'worker.py'),str(jobpath)],check=True);return json.loads((P/job['output']).read_text())
    for j,source in enumerate(s['sources']):
        if not gate:unrun.extend([f'plant{j}_original',f'plant{j}_conjugate']);continue
        pair=[execute(s['cases'][2*j+i]) for i in range(2)] # BOTH freeze before any truth/suffix comparison.
        for i,fit in enumerate(pair):
            full=source['raw'] if i==0 else source['conjugate_raw'];evaluation=evaluate(fit,full,source['plain'],model,s['names']);records.append({'name':fit['name'],'fit_sha256':sha(P/(fit['name']+'_fit.json')),'evaluation':evaluation});gate=gate and evaluation['passed'];print(json.dumps({'evaluated':fit['name'],'train_correct':evaluation.get('train_correct'),'suffix_correct':evaluation.get('suffix_correct'),'passed':evaluation['passed']}),flush=True)
    actualfits=0
    if gate:
        actual=json.loads((ROOT/'data/corpus.json').read_text())['full'];oldpath=P.parent/'common_clock_probe/inputs.json';old=json.loads(oldpath.read_text());datasets=[('target',list(actual.values()))]+[('matched'+str(j),list(c['raw'].values())) for j,c in enumerate(old['controls'])]
        for name,full in datasets:
            prefix=[row[:2*len(row)//3] for row in full];part=solver.solve(prefix,83,26,{'states':50000,'new_predicates':200000,'queries':10000000,'seconds':120})
            if part['status']!='SAT':records.append({'name':name,'status':'UNKNOWN_INITIALIZER','partition':part});continue
            bag.validate(part,prefix,83,26,not part['nodes']);ns=np.array(list(map(len,prefix)),np.int64);raw=np.array([v for row in prefix for v in row],np.int64);path=P/(name+'.npz');np.savez_compressed(path,raw=raw,starts=np.r_[0,np.cumsum(ns)[:-1]].astype(np.int64),lengths=ns,grams=windows(prefix),counts=np.bincount(raw,minlength=83));case={'name':name,'input_npz':path.name,'input_sha256':sha(path),'partition':part};(P/(name+'_case.json')).write_text(json.dumps(case,indent=2)+'\n');fit=execute(case);actualfits+=1;records.append({'name':name,'fit_sha256':sha(P/(name+'_fit.json')),'evaluation':evaluate(fit,full,None,model,s['names'])})
    else:unrun.extend(['target']+['matched'+str(j) for j in range(16)])
    report={'gate_passed':gate,'records':records,'unrun':unrun,'actual_control_fits':actualfits,'inputs_sha256':sha(P/'inputs.json'),'preflight_sha256':sha(P/'preflight_audit.json'),'producer_sha256':sha(Path(__file__))};(P/'report.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
