"""Read-only descriptive review after the independent audit; no fitting."""
import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def main():
    a=json.loads((P/'audit.json').read_text());r=json.loads((P/'report.json').read_text());assert a['status']=='PASS_PIVOT_SWAP_AUDIT' and a['checker_sha256']==sha(P/'check.py') and a['report_sha256']==sha(P/'report.json');cases={c['name']:c for c in a['summary']};target=cases.get('target');controls=[c for c in a['summary'] if c['name'].startswith('joint')];rank=None;body=None
    if target and target['status']=='COMPLETE':
        ev=next(c['evaluation'] for c in r['records'] if c['name']=='target');body=ev['frozen_body_text']
        if len(controls)==16 and all(c['status']=='COMPLETE' for c in controls):rank={split:sum(target[split+'_score']>c[split+'_score'] for c in controls) for split in ('training','suffix')}
    out={'gate_passed':a['gate_passed'],'calibration':[c for c in a['summary'] if c['name'].startswith('plant')],'target':target,'admitted_control_count':a['admitted_controls'],'controls_strictly_outscored':rank,'frozen_body_text':body,'frozen_body_text_sha256':digest(body) if body else None,'manual_reading_required':body is not None,'scope':'Scores descriptive only/no pvalue. Physical replay proves compatibility only; initial C is gauge. Full9bodymeaning must be assessed separately. No automatic solution/exclusion.','audit_sha256':sha(P/'audit.json'),'reviewer_sha256':sha(Path(__file__))};(P/'review.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
