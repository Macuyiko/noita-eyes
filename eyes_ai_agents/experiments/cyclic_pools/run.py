import hashlib,json,time
from pathlib import Path
from model import digest,evaluate
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def scopes(full,names):
    for policy in [0,1]:
        for part in ['prefix','full']:
            ends=[2*len(row)//3 if part=='prefix' else len(row) for row in full];rows=[row[policy:end] for row,end in zip(full,ends)]
            yield f'h{policy}_{part}',rows,[policy]*9,dict(policy=policy,part=part,names=names,ranges=[[policy,end] for end in ends],cells=sum(map(len,rows)))
def transport(result,mapping):
    certificates=[]
    for cert in result['certificates']:
        a,b=sorted([mapping[cert['a']],mapping[cert['b']]])
        certificates.append(dict(cert,a=a,b=b,repeated=mapping[cert['repeated']]))
    return dict(witness=[mapping[c] for c in result['search']['witness']],certificates=certificates)
def main():
    started=time.monotonic();pre=json.loads((HERE/'preflight.json').read_text());assert pre['status']=='PASS_NECESSITY_ONLY'
    for name,h in pre['code'].items():assert sha(HERE/name)==h
    corpus=ROOT/'data/corpus.json';assert sha(corpus)==pre['corpus_sha256']=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';data=json.loads(corpus.read_text());names=data['names'];full=[data['full'][n] for n in names];assert sum(map(len,full))==1036
    controlfile=ROOT/'experiments/factoradic_walk/results/report.json';controls=json.loads(controlfile.read_text())['controls'];assert len(controls)==16;actual={};allcontrols=[]
    for scope,rows,bases,meta in scopes(full,names):
        actual[scope]=dict(meta,**evaluate(rows,names,bases));print(scope,actual[scope]['conclusion'],'witness',actual[scope]['search']['witness'],flush=True)
    for control in controls:
        rows=control['rows'];mapping={}
        for old,new in zip(full,rows):
            assert len(old)==len(new)
            for a,b in zip(old,new):
                if a in mapping:assert mapping[a]==b
                mapping[a]=b
        assert set(mapping)==set(range(83)) and set(mapping.values())==set(range(83));entry=dict(index=control['index'],raw_sha256=digest(rows),bijection=[mapping[c] for c in range(83)],scopes={})
        for scope,words,bases,meta in scopes(rows,names):entry['scopes'][scope]=dict(meta,**evaluate(words,names,bases),transported_actual=transport(actual[scope],mapping))
        allcontrols.append(entry)
    report=dict(experiment='N119',actual=actual,controls=allcontrols,graph_searches=4*(1+len(controls)),corpus_sha256=sha(corpus),preflight_sha256=sha(HERE/'preflight.json'),controls_source_sha256=sha(controlfile),coordinate_convention='zero-based/header-inclusive/half-open; certificate endpoints i<j, interval[i:j+1)',code={name:sha(HERE/name) for name in ['PROTOCOL.md','model.py','preflight.py','run.py']},seconds=time.monotonic()-started,scope='Necessary pair incompatibility clique bounds for fixed cyclic per-class pools only; controls are isomorphic, not statisticalreplications. No learned key/plaintext/language or broad cipher exclusion.',solution_claim=False)
    (HERE/'report.json').write_text(json.dumps(report,indent=2)+'\n');print('N119 done',report['graph_searches'],'graphs',round(report['seconds'],3),'seconds',flush=True)
if __name__=='__main__':main()
