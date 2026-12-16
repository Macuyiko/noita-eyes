"""POST-EVALUATION oracle identifiability diagnostic, no fitter or selection."""
import hashlib,importlib.util,json
from pathlib import Path
P=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('bag',P.parent/'bag_partition/check.py');bag=importlib.util.module_from_spec(spec);spec.loader.exec_module(bag)
def evaluate(F,full,names):
    prefix=[row[:2*len(row)//3] for row in full];pools=[[v for v in range(83) if F[v]==c] for c in range(26)];pools=[p for p in pools if p];phases=[bag.phase_sets(prefix,set(pool)) for pool in pools];frozen=bag.suffix({'pools':pools,'prefix_phases':phases},full,0,names)
    fullphases=[bag.phase_sets(full,set(pool)) for pool in pools]
    return {'smallest_prefix_phase_suffix_violations':frozen['suffix_duplicate_violations'],'first_failure':frozen['first_failure'],'prefix_phase_domains':phases,'ambiguous_panel_pool_phases':sum(len(ts)>1 for pool in phases for ts in pool),'all_full_phase_domains_nonempty':all(all(panel) for panel in fullphases),'full_phase_domains':fullphases,'phase_domains_shrink_monotonically':all(set(fs)<=set(ps) for p,f in zip(phases,fullphases) for ps,fs in zip(p,f))}
def main():
    assert (P/'report.json').exists();s=json.loads((P/'inputs.json').read_text());p=s['sources'][0];out=[]
    for kind in ('original','conjugate'):
        full=p['raw'] if kind=='original' else p['conjugate_raw'];truth=p['F'] if kind=='original' else p['conjugate_F'];fitpath=P/('plant0_'+kind+'_fit.json');fit=json.loads(fitpath.read_text());F=fit['mapping'];seen={v for row in full for v in row};prefixseen={v for row in full for v in row[:2*len(row)//3]};wrong=[v for v in range(83) if F[v]!=truth[v]];oracle=evaluate(truth,full,s['names']);selected=evaluate(F,full,s['names']);assert oracle['all_full_phase_domains_nonempty'] and oracle['phase_domains_shrink_monotonically'] and selected['phase_domains_shrink_monotonically'];out.append({'case':fit['name'],'wrong_raw_map_entries':wrong,'raw_absent_full':sorted(set(range(83))-seen),'raw_absent_prefix':sorted(set(range(83))-prefixseen),'wrong_entries_all_absent_full':all(v not in seen for v in wrong),'oracle_supplied_true_map':oracle,'selected_map':selected,'fit_sha256':sha(fitpath)})
    result={'timing':'POST-EVALUATION; gate unchanged/failed; no fit, key/phase selection or rescue','cases':out,'inputs_sha256':sha(P/'inputs.json'),'original_report_sha256':sha(P/'report.json'),'diagnostic_sha256':sha(Path(__file__))};(P/'phase_diagnostic.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'timing':result['timing'],'cases':[{k:v for k,v in x.items() if k not in ('oracle_supplied_true_map','selected_map')}|{'oracle_smallest_phase_failures':x['oracle_supplied_true_map']['smallest_prefix_phase_suffix_violations'],'selected_smallest_phase_failures':x['selected_map']['smallest_prefix_phase_suffix_violations'],'selected_any_full_phase_feasible':x['selected_map']['all_full_phase_domains_nonempty']} for x in out]}))
if __name__=='__main__':main()
