"""Independent segmentation audit of post-fit phase diagnostic; stdlib only."""
import copy,hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def phases(full,pool):
    L=len(pool);out=[]
    for row in full:
        stream=[v for v in row if v in pool];valid=[]
        for t in range(L):
            blocks=[stream[:t]]+[stream[start:start+L] for start in range(t,len(stream),L)]
            if all(len(set(block))==len(block) for block in blocks):valid.append(t)
        out.append(valid)
    return out
def diagnostic(F,full,names):
    prefix=[row[:2*len(row)//3] for row in full];pools=[{v for v in range(83) if F[v]==c} for c in range(26)];pools=[p for p in pools if p];pd=[phases(prefix,p) for p in pools];fd=[phases(full,p) for p in pools];bad=[]
    for k,pool in enumerate(pools):
        L=len(pool)
        for m,row in enumerate(full):
            stream=[(pos,v) for pos,v in enumerate(row) if v in pool];t=min(pd[k][m]);blocks=[stream[:t]]+[stream[start:start+L] for start in range(t,len(stream),L)];i=0
            for blockid,block in enumerate(blocks):
                seen=set()
                for pos,v in block:
                    if v in seen:
                        assert pos>=2*len(row)//3;bad.append({'panel':names[m],'position':pos,'pool':k,'raw':v,'projected_position':i,'initial_partial_length':t,'block':blockid-1})
                    seen.add(v);i+=1
    # When t=0 the empty initial block is retained, so index-1 is still correct.
    return {'smallest_prefix_phase_suffix_violations':len(bad),'first_failure':min(bad,key=lambda x:(names.index(x['panel']),x['position'])) if bad else None,'prefix_phase_domains':pd,'ambiguous_panel_pool_phases':sum(len(ts)>1 for p in pd for ts in p),'all_full_phase_domains_nonempty':all(all(panel) for panel in fd),'full_phase_domains':fd,'phase_domains_shrink_monotonically':all(set(fs)<=set(ps) for p,f in zip(pd,fd) for ps,fs in zip(p,f))}
def validate(d,s):
    assert d['inputs_sha256']==sha(P/'inputs.json') and d['original_report_sha256']==sha(P/'report.json') and d['diagnostic_sha256']==sha(P/'phase_diagnostic.py')
    p=s['sources'][0]
    for i,c in enumerate(d['cases']):
        full=p['raw'] if i==0 else p['conjugate_raw'];truth=p['F'] if i==0 else p['conjugate_F'];fitpath=P/(c['case']+'_fit.json');assert sha(fitpath)==c['fit_sha256'];F=json.loads(fitpath.read_text())['mapping'];seen={v for row in full for v in row};prefixseen={v for row in full for v in row[:2*len(row)//3]};wrong=[v for v in range(83) if F[v]!=truth[v]]
        assert c['wrong_raw_map_entries']==wrong and c['raw_absent_full']==sorted(set(range(83))-seen) and c['raw_absent_prefix']==sorted(set(range(83))-prefixseen) and c['wrong_entries_all_absent_full']==all(v not in seen for v in wrong)
        assert c['oracle_supplied_true_map']==diagnostic(truth,full,s['names']) and c['selected_map']==diagnostic(F,full,s['names'])
def main():
    d=json.loads((P/'phase_diagnostic.json').read_text());s=json.loads((P/'inputs.json').read_text());validate(d,s)
    assert phases([[0]],{0,1})==[[0,1]] and phases([[0,0,1]],{0,1})==[[1]]
    damage=0
    for mode in range(3):
        bad=copy.deepcopy(d)
        if mode==0:bad['cases'][0]['oracle_supplied_true_map']['smallest_prefix_phase_suffix_violations']+=1
        elif mode==1:bad['cases'][0]['oracle_supplied_true_map']['prefix_phase_domains'][0][0]=[]
        else:bad['cases'][0]['wrong_entries_all_absent_full']=False
        try:validate(bad,s)
        except AssertionError:damage+=1
    assert damage==3;out={'status':'PASS_POSTFIT_PHASE_IDENTIFIABILITY_DIAGNOSTIC','cases':len(d['cases']),'damage_cases':damage,'tiny_counterexample':{'pool':[0,1],'prefix':[0],'prefix_phases':[0,1],'full':[0,0,1],'full_phase':[1],'smallest_prefix_phase_fails':True},'diagnostic_sha256':sha(P/'phase_diagnostic.json'),'checker_sha256':sha(Path(__file__)),'meaning':'True letter map can fail arbitrary smallest-prefix phase prediction. Selected maps are correct on all observed glyphs but full bag-incompatible with their frozen unobserved-label assignments. Original strict gate stays failed; no fit/selection/actual authorization rescue.'};(P/'phase_diagnostic_audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
