import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def main():
    a=json.loads((P/'audit.json').read_text());r=json.loads((P/'report.json').read_text());assert a['status']=='PASS_BODY_BAG_TEXT_AUDIT' and a['report_sha256']==sha(P/'report.json') and a['checker_sha256']==sha(P/'check.py');cases={x['name']:x for x in a['summary']};comparison=None;target=cases.get('target');controls=[cases.get('matched'+str(j)) for j in range(16)];text=None
    if target and target['status']=='COMPLETE':
        ev=next(x['evaluation'] for x in r['records'] if x['name']=='target');text=ev['frozen_body_text']
        if all(c and c['status']=='COMPLETE' for c in controls):comparison={split:sum(target[split+'_score']>c[split+'_score'] for c in controls) for split in ('training','suffix')}
    out={'gate_passed':a['gate_passed'],'calibration':[x for x in a['summary'] if x['name'].startswith('plant')],'target':target,'controls_strictly_outscored':comparison,'frozen_body_text':text,'frozen_body_text_sha256':digest(text) if text else None,'manual_reading':'All9complete actual decoded body strings inspected; no coherent complete English text identified.' if text else 'No actual fit admitted.','scope':'Descriptive ranks only, no pvalue. Metadata outside cipher is a hypothesis; whole1036retained/original cuts unchanged. No general exclusion or solution.','audit_sha256':sha(P/'audit.json'),'reviewer_sha256':sha(Path(__file__))};(P/'review.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='frozen_body_text'},indent=2))
if __name__=='__main__':main()
