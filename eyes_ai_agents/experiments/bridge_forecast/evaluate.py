import hashlib
import json
from collections import Counter
from pathlib import Path

P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    frozen=json.loads((P/'freeze.json').read_text());cp=ROOT/'data/corpus.json'
    assert frozen['input_sha256']==sha(cp) and frozen['code_sha256']==sha(P/'prepare.py') and frozen['plan_sha256']==sha(P/'PLAN.md')
    c=json.loads(cp.read_text())['full'];out=[];counts=Counter()
    for q,g in zip(frozen['actual']['queries'],frozen['affine_control']['queries']):
        n,i=q['target'];value=c[n][i]
        outcome='UNKNOWN' if q['status']=='UNKNOWN' else ('CORRECT' if q['predicted']==value else 'WRONG')
        assert (g['predicted']==(17*value+9)%83)==(q['predicted']==value)
        counts[outcome]+=1;out.append(dict(**q,actual=value,outcome=outcome))
    result=dict(freeze_sha256=sha(P/'freeze.json'),code_sha256=sha(Path(__file__)),
                counts=dict(counts),queries=out,entailed_checks_not_predictions=22,control_invariance='PASS')
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main()
