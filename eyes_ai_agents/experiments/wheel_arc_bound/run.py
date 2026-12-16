import hashlib,json,time
from pathlib import Path
import model
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    pre=json.loads((HERE/'preflight.json').read_text());assert pre['status']=='PASS_MECHANICAL_NECESSITY_NOT_KEY_RECOVERY'
    for f,h in pre['code'].items():assert sha(HERE/f)==h
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';data=json.loads(corpus.read_text());names=data['names'];raw=[data['full'][n] for n in names]
    n98=ROOT/'experiments/factoradic_walk/results/report.json';controls=json.loads(n98.read_text())['controls'];cases=[('actual',raw)]+[(f"control{c['index']}",c['rows']) for c in controls];results=[]
    for name,rows in cases:
        for part in ['prefix','full']:
            selected=[r[:2*len(r)//3] for r in rows] if part=='prefix' else rows;started=time.monotonic();r=model.evaluate(selected,names);r.update(case=name,part=part,cells=sum(map(len,selected)),raw_rows=rows,analyzed_rows=selected,seconds=time.monotonic()-started);results.append(r);print(name,part,r['conclusion'],'clique',r['search']['lower_bound'],'edges',r['edges'],flush=True)
    report=dict(experiment='N126',results=results,corpus_sha256=sha(corpus),N98_sha256=sha(n98),preflight_sha256=sha(HERE/'preflight.json'),code={f:sha(HERE/f) for f in ['PROTOCOL.md','model.py','preflight.py','run.py']},solution_claim=False)
    with (HERE/'report.json').open('x') as f:json.dump(report,f,indent=2)
if __name__=='__main__':main()
