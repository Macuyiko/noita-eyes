"""Independent segmentation replay of phase-domain reports; no fit imports."""
import copy,hashlib,importlib.util,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
spec=importlib.util.spec_from_file_location('segment_audit',P.parent/'bag_language/phase_diagnostic_check.py');independent=importlib.util.module_from_spec(spec);spec.loader.exec_module(independent)
def validate(ev,F,full,names):
    result=independent.diagnostic(F,full,names);pools=[[v for v in range(83) if F[v]==c] for c in range(26)];pools=[p for p in pools if p];prefix=result['prefix_phase_domains'];surviving=result['full_phase_domains'];expected={'prefix':prefix,'surviving_suffix':surviving,'nonempty_full_encoder_domains':result['all_full_phase_domains_nonempty'],'frozen_domain_key_sha256':digest([F,pools,prefix])};assert ev['phase_domains']==expected and result['phase_domains_shrink_monotonically'] and ev['decoder_key_sha256']==digest(F) and ev['bag']['suffix_duplicate_violations']==result['smallest_prefix_phase_suffix_violations'] and ev['bag']['first_failure']==result['first_failure'];return result
def main():
    s=json.loads((P/'inputs.json').read_text());r=json.loads((P/'report.json').read_text());oldpath=P.parent/'common_clock_probe/inputs.json';old=json.loads(oldpath.read_text());datasets={'target':list(json.loads((ROOT/'data/corpus.json').read_text())['full'].values()),**{'matched'+str(j):list(c['raw'].values()) for j,c in enumerate(old['controls'])}};summary=[];first=None
    for rec in r['records']:
        name=rec['name']
        if 'evaluation' not in rec or rec['evaluation'].get('status')=='UNKNOWN':continue
        if name.startswith('plant'):
            idx=int(name[5]);source=s['sources'][idx];full=source['conjugate_raw'] if name.endswith('conjugate') else source['raw']
        else:full=datasets[name]
        path=P/(name+'_fit.json');assert sha(path)==rec['fit_sha256'];F=json.loads(path.read_text())['mapping'];result=validate(rec['evaluation'],F,full,s['names']);summary.append({'name':name,'nonempty_full_encoder_domains':result['all_full_phase_domains_nonempty'],'legacy_smallest_phase_violations':result['smallest_prefix_phase_suffix_violations']})
        if name=='target':first=(rec['evaluation'],F,full)
    assert first is not None;ev,F,full=first;damages=0
    for mode in range(3):
        bad=copy.deepcopy(ev)
        if mode==0:bad['phase_domains']['prefix'][0][0]=[]
        elif mode==1:bad['phase_domains']['surviving_suffix'][0][0]=[-1]
        else:bad['phase_domains']['nonempty_full_encoder_domains']=not bad['phase_domains']['nonempty_full_encoder_domains']
        try:validate(bad,F,full,s['names'])
        except AssertionError:damages+=1
    assert damages==3;out={'status':'PASS_INDEPENDENT_SEGMENTATION_PHASE_DOMAINS','summary':summary,'damage_cases':damages,'inputs_sha256':sha(P/'inputs.json'),'report_sha256':sha(P/'report.json'),'control_source_sha256':sha(oldpath),'segmentation_helper_sha256':sha(P.parent/'bag_language/phase_diagnostic_check.py'),'checker_sha256':sha(Path(__file__)),'scope':'Independent of shared occurrence/block-index phase-report helper used by producer/main auditor. Literal block segmentation verifies fixed prefix domains and suffix survival; no new fit/phase choice/encoder-key or solution claim.'};(P/'phase_audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
