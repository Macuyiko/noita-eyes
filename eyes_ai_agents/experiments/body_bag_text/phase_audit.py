"""Independent literal block segmentation under original full-body coordinates."""
import copy,hashlib,importlib.util,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
helper=P.parent/'bag_language/phase_diagnostic_check.py';spec=importlib.util.spec_from_file_location('segment',helper);segment=importlib.util.module_from_spec(spec);spec.loader.exec_module(segment)
def validate(ev,F,full,names):
    rows=[[v for t,v in enumerate(row) if 1<=t<2*len(row)//3] for row in full];body=[[v for t,v in enumerate(row) if t>=1] for row in full];pools=[{v for v in range(83) if F[v]==c} for c in range(26)];pools=[p for p in pools if p];pd=[segment.phases(rows,p) for p in pools];fd=[segment.phases(body,p) for p in pools];expected={'prefix':pd,'surviving_suffix':fd,'nonempty_full_encoder_domains':all(all(m) for m in fd),'frozen_domain_key_sha256':digest([F,[sorted(p) for p in pools],pd])};assert ev['phase_domains']==expected and all(set(fs)<=set(ps) for p,f in zip(pd,fd) for ps,fs in zip(p,f)) and ev['decoder_key_sha256']==digest(F) and ev['external_headers']==[row[0] for row in full];bad=[]
    for k,pool in enumerate(pools):
        L=len(pool)
        for m,row in enumerate(full):
            stream=[(pos,v) for pos,v in enumerate(row) if pos>=1 and v in pool];t=min(pd[k][m]);blocks=[stream[:t]]+[stream[start:start+L] for start in range(t,len(stream),L)];i=0
            for blockid,block in enumerate(blocks):
                seen=set()
                for pos,v in block:
                    if v in seen:
                        assert pos>=2*len(row)//3;bad.append({'panel':names[m],'position':pos,'pool':k,'raw':v,'projected_position':i,'initial_partial_length':t,'block':blockid-1})
                    seen.add(v);i+=1
    assert len(bad)==ev['bag']['suffix_duplicate_violations'] and ev['bag']['suffix_draws']==348 and ev['bag']['first_failure']==(min(bad,key=lambda x:(names.index(x['panel']),x['position'])) if bad else None);return expected['nonempty_full_encoder_domains'],len(bad)
def main():
    s=json.loads((P/'inputs.json').read_text());r=json.loads((P/'report.json').read_text());datasets={'target':list(json.loads((ROOT/'data/corpus.json').read_text())['full'].values()),**{c['name']:c['rows'] for c in s['controls']}};summary=[];first=None
    for rec in r['records']:
        name=rec['name']
        if 'evaluation' not in rec or rec['evaluation'].get('status')=='UNKNOWN':continue
        if name.startswith('plant'):
            source=s['sources'][int(name[5])];full=source['conjugate_raw'] if name.endswith('conjugate') else source['raw']
        else:full=datasets[name]
        path=P/(name+'_fit.json');assert sha(path)==rec['fit_sha256'];F=json.loads(path.read_text())['mapping'];compatible,violations=validate(rec['evaluation'],F,full,s['names']);summary.append({'name':name,'full_encoder_compatible':compatible,'legacy_phase_violations':violations})
        if first is None:first=(rec['evaluation'],F,full)
    ev,F,full=first;damages=0
    for mode in range(3):
        bad=copy.deepcopy(ev)
        if mode==0:bad['phase_domains']['prefix'][0][0]=[]
        elif mode==1:bad['phase_domains']['surviving_suffix'][0][0]=[-1]
        else:bad['phase_domains']['nonempty_full_encoder_domains']=not bad['phase_domains']['nonempty_full_encoder_domains']
        try:validate(bad,F,full,s['names'])
        except AssertionError:damages+=1
    assert damages==3;out={'status':'PASS_BODY_LITERAL_SEGMENTATION_AUDIT','summary':summary,'damage_cases':damages,'coordinates':s['coordinates'],'inputs_sha256':sha(P/'inputs.json'),'report_sha256':sha(P/'report.json'),'segmentation_helper_sha256':sha(helper),'checker_sha256':sha(Path(__file__)),'scope':'All reported body-prefix/full phase domains and original-full-coordinate point failures. No fitting or suffix-selected phase; independent of shared occurrence-index report helper.'};(P/'phase_audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
