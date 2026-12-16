"""Post-audit descriptive ranks and complete unchanged target text."""
import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    a=json.loads((P/'audit.json').read_text());r=json.loads((P/'report.json').read_text());assert a['status']=='PASS_STATE_FIELD_LANGUAGE_AUDIT' and a['checker_sha256']==sha(P/'check.py') and a['report_sha256']==sha(P/'report.json')
    byname={c['name']:c for c in a['summary']};target=byname.get('target');controls=[c for c in a['summary'] if c['name'].startswith('joint')];out={'calibration':[c for c in a['summary'] if c['name'].startswith('plant')],'gate_passed':a['gate_passed'],'target':target,'controls_outscored':None,'audit_sha256':sha(P/'audit.json'),'reviewer_sha256':sha(Path(__file__))}
    if target and target['status']=='COMPLETE':
        body=next(c['evaluation']['frozen_body_text'] for c in r['records'] if c['name']=='target');out['frozen_body_text']=body;raw=json.loads((ROOT/'data/corpus.json').read_text())['full'];text='Frozen state-field model output; NOT recovered plaintext.\nPositions0/1 are metadata/state; body b=fullpos-2.\nNormalized key SHA256 '+target['decoder_key_sha256']+'\n\n'
        for name,v in body.items():assert len(v)==len(raw[name])-2;text+=name+'\n'+v+'\n\n'
        (P/'TARGET_OUTPUT.txt').write_text(text,encoding='utf8')
        if len(controls)==16 and all(c['status']=='COMPLETE' for c in controls):out['controls_outscored']={k:sum(target[k+'_score']>c[k+'_score'] for c in controls) for k in ('training','suffix')}
    (P/'review.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
