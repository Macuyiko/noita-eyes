import json
from pathlib import Path
import run
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
def main():
    original=json.loads((P/'result.json').read_text());assert original['terminal'] and not original['gate'] and original['actual'] is None and original['control'] is None
    m=run.model();rows=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,rows.values()))==1036
    ci=json.loads((ROOT/'experiments/omission_actual/inputs.json').read_text());control=dict(zip(rows,next(c['full'] for c in ci['cases'] if c['name']=='control')))
    r={'original_sha256':run.sha(P/'result.json'),'plan_sha256':run.sha(P/'EXPLORATORY.md'),'code_sha256':run.sha(Path(__file__)),'actual':None,'control':None}
    for label,data,seed in [('actual',rows,334500),('control',control,334600)]:
        r[label]=run.fit(data,m,seed,label);(P/'exploratory.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print(label,r[label]['suffix_score'],flush=True)
        for name,text in r[label]['texts'].items():print(name,text,flush=True)
if __name__=='__main__':main()
