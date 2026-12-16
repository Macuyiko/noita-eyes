import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from alternating import literal, local, patterns, replay
from run import CORPUS, HERE, sha
from simple import generate, sign_tables


def case(job):
    kind,raw,k,rows,names,truth=job
    inventory=patterns(rows,names,raw)
    reports=[]
    for u,classes in sorted(sign_tables(k).items()):
        if 'periodic' not in classes:
            continue
        sample=None
        fail=None
        count=0
        for word,(name,start) in inventory.items():
            q=local(word,u,k)
            count+=1
            if q is None:
                fail=dict(word=word,panel=name,start=start)
                assert not literal(word,u,k)
                break
            replay(word,u,k,q)
            if sample is None:
                sample=dict(word=word,panel=name,start=start,chart=q)
        if truth is not None and u==truth:
            assert fail is None
        reports.append(dict(bits=u,period=min(p for p in range(1,7) if u[p:]==u[:-p]),
                            checked=count,failed=fail,sample=sample))
    return dict(kind=kind,raw=raw,k=k,truth=truth,scan=reports,total_windows=len(inventory),
                data_sha256=sha(json.dumps(rows).encode()))


def main():
    data=CORPUS.read_bytes()
    ct=json.loads(data)
    full=[ct['full'][name] for name in ct['names']]
    assert sum(map(len,full))==1036
    cases=[]
    for f in (0,1):
        rows=[r[f:] for r in full]
        for k in range(21,41):
            cases.append(('eyes',f,k,rows,ct['names'],None))
        for k in (27,37):
            control,_,bits=generate(rows,k,k,'periodic',119700+10*f+k)
            cases.append(('plant',f,k,control,ct['names'],bits))
    out=dict(corpus_sha256=sha(data),code_sha256=sha(Path(__file__).read_bytes()),
             local_sha256=sha((HERE/'alternating.py').read_bytes()),cases=[])
    with ProcessPoolExecutor(max_workers=8) as pool:
        for row in pool.map(case,cases):
            out['cases'].append(row)
            dest=HERE/'periodic.json'
            stage=dest.with_suffix('.tmp')
            stage.write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
            stage.replace(dest)
            print(row['kind'],row['raw'],row['k'],len(row['scan']),
                  sum(c['failed'] is not None for c in row['scan']),flush=True)


if __name__=='__main__':
    main()
