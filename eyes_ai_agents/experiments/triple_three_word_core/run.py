from concurrent.futures import ThreadPoolExecutor,as_completed
import gzip
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import sys
import time
import encoding
import engine

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
INDICES=[0,1,3]


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def decode_old_witness(old):
    phase=old['phases'][2];record=next(r for r in phase['terminal'].values() if r['status']=='SAT')
    path=ROOT/'experiments/triple_action_cnf'/f"source_1_{record['index']:03}.model.json";assert sha(path)==record['model_sha256']
    signed=set(json.loads(path.read_text()));masks=[sum(1<<c for c in t) for t in itertools.combinations(range(9),3)]
    chart=[]
    for x in range(84):
        choices=[t for t in range(84) if 1+x*84+t in signed];assert len(choices)==1;chart.append(masks[choices[0]])
    actions=[]
    for j in range(3):
        p=[]
        for a in range(9):
            choices=[b for b in range(9) if 1+84*84+84*9+j*81+a*9+b in signed];assert len(choices)==1;p.append(choices[0])
        actions.append(p)
    actions.append(record['last']);return chart,[actions[i] for i in INDICES],path


def check_positive(chart,actions,maps):
    model=encoding.build(9,maps,actions[-1]);values=encoding.assignment(model,chart,actions);signed=set(values)
    assert all(any(lit in signed for lit in c) for c in model['clauses'])
    return {'chart':chart,'actions':actions,'variables':model['top'],'clauses':len(model['clauses']),
            'cnf_sha256':hashlib.sha256(encoding.dimacs(model)).hexdigest(),
            'assignment_sha256':hashlib.sha256(json.dumps(values).encode()).hexdigest()}


def main():
    assert not (HERE/'result.json').exists()
    started=time.monotonic();assert sha(HERE/'encoding.py')==sha(ROOT/'experiments/triple_action_cnf/encoding.py')
    small=engine.tiny();(HERE/'calibration.json').write_text(json.dumps(small,indent=2)+'\n')
    corpus=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,corpus.values()))==1036
    oldpath=ROOT/'experiments/triple_action_cnf/result.json';old=json.loads(oldpath.read_text());sourcespath=ROOT/'experiments/moving_triple_blank/sources.json';sources=json.loads(sourcespath.read_text())
    knownpath=ROOT/'experiments/triple_action_cnf/supplied.json';known=json.loads(knownpath.read_text());positive=[]
    for i,s in enumerate(sources):
        allmaps=engine.transport(s['panels']);maps=[allmaps[j] for j in INDICES]
        positive.append({'source':f'physical_{i}',**check_positive(known[i]['chart'],[known[i]['actions'][j] for j in INDICES],maps)})
    chart,actions,witnesspath=decode_old_witness(old);allmaps=engine.transport(sources[1]['panels'])
    positive.append({'source':'reused_unknown_geometry_1',**check_positive(chart,actions,[allmaps[j] for j in INDICES])})
    (HERE/'positive.json').write_text(json.dumps(positive,indent=2)+'\n')
    maps=[engine.transport(corpus)[j] for j in INDICES];cases=old['phases'][0]['cases'];assert len(cases)==9
    paths=[ROOT/'data/corpus.json',sourcespath,oldpath,knownpath,witnesspath,ROOT/'experiments/triple_action_rup/audit.json',HERE/'PLAN.md',HERE/'encoding.py',HERE/'engine.py',HERE/'gauge.py',HERE/'rup.py',HERE/'run.py',HERE/'calibration.json',HERE/'positive.json']
    hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in paths}
    result=engine.phase('actual',maps,cases);assert all(sha(ROOT/p)==h for p,h in hashes.items())
    out={'complete':True,'word_indices':INDICES,'phase':result,'hashes':hashes,'seconds':time.monotonic()-started}
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n');print('three-word core',result['status'],flush=True)


if __name__=='__main__':main()
