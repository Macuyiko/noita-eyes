import hashlib
import importlib.util
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
PRIMARY=HERE/'run.py'
spec=importlib.util.spec_from_file_location('unchanged_pipeline',PRIMARY)
P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P);S=P.S


def source(lengths):
    rng=random.Random(649001);a=rng.randrange(1,83);b=rng.randrange(83)
    labels=[((v-b)*pow(a,-1,83))%83 for v in range(83)];deck=rng.sample(range(13),13)
    inputs=[]
    for n in lengths:
        ops=[]
        while len(ops)<n:
            code=rng.randrange(71)
            if ops and code>=66 and code==ops[-1]:
                continue
            ops.append(code)
        inputs.append(ops)
    rows=[]
    for ops in inputs:
        cards=deck[:];row=[]
        for code in ops:
            if code>=66:
                row.append(labels[78+code-66])
            else:
                i,j=S.HEADS[code];row.append(labels[S.PAIRS.index(tuple(sorted((cards[i],cards[j]))))])
                cards[0],cards[i],cards[j]=cards[i],cards[j],cards[0]
        rows.append(row)
    assert all(x!=y for row in rows for x,y in zip(row,row[1:]))
    return dict(seed=649001,a=a,b=b,labels=labels,deck=deck,inputs=inputs,rows=rows,
                source_sha256=S.digest(rows),input_sha256=S.digest(inputs),
                key_sha256=S.digest(dict(a=a,b=b,labels=labels,deck=deck)))


def main():
    assert (HERE/'result.json').exists(),'primary job must finish first'
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];lengths=[len(full[n]) for n in S.NAMES]
    src=source(lengths);(HERE/'matched_source.json').write_text(json.dumps(src,indent=2)+'\n',encoding='utf-8')
    result=P.run_dataset(src['rows'],'matched_control')
    truth=any((k['a'],k['b'],k['deck'])==(src['a'],src['b'],src['deck']) for k in result['survivors'])
    passed=result['complete'] and truth and all(k['full_decoded']==src['inputs'] for k in result['survivors'])
    files=[ROOT/'data/corpus.json',PRIMARY,P.CHART,P.ENSEMBLE,HERE/'MATCHED_CONTROL_PLAN.md',Path(__file__),HERE/'matched_source.json',HERE/'matched_control.json']
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    out=dict(hashes=hashes,recovery_pass=bool(passed),post_admission=True,status_counts=result['status_counts'])
    (HERE/'matched_result.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
