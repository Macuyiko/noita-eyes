"""Descriptive post-audit review; no head/key/mode reselection."""
import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def main():
    a=json.loads((P/'audit.json').read_text());r=json.loads((P/'report.json').read_text());assert a['status']=='PASS_FINNISH_FIXED_TOP_IV_AUDIT' and a['checker_sha256']==sha(P/'check.py') and a['report_sha256']==sha(P/'report.json');summary={}
    for mode,items in a['summary'].items():
        cases={c['name']:c for c in items['cases']};target=cases.get(mode+'_target');controls=[c for c in items['cases'] if '_joint' in c['name']];rank=None;body=None;heads=None
        if target and target['status']=='COMPLETE':
            ev=next(c['evaluation'] for c in r['modes'][mode]['records'] if c['name']==mode+'_target');body=ev['frozen_body_text'];fit=json.loads((P/(mode+'_target_fit.json')).read_text());heads=[x['best_head'] for x in fit['records']]
            if len(controls)==16 and all(c['status']=='COMPLETE' for c in controls):rank={split:sum(target[split+'_score']>c[split+'_score'] for c in controls) for split in ('training','suffix')}
        summary[mode]={'gate_passed':items['gate_passed'],'calibration':[c for c in items['cases'] if '_p' in c['name']],'target':target,'controls_strictly_outscored':rank,'target_restart_best_heads':heads,'frozen_body_text':body,'frozen_body_text_sha256':digest(body) if body else None}
    out={'modes':summary,'admitted_controls':a['admitted_controls'],'scope':'Descriptive ranks only/no pvalue. Head and mode choices frozen by training. Complete bodies require manual meaning assessment; re-encoding is compatibility only. No automatic cipher/language exclusion or solution.','audit_sha256':sha(P/'audit.json'),'reviewer_sha256':sha(Path(__file__))};(P/'review.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
