from collections import Counter
from concurrent.futures import ThreadPoolExecutor,as_completed
from hashlib import sha256
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

from run import HERE,check,docker,literal_times


def payload(rows,inventories):
    lines=['0']
    for times in literal_times(rows,83):
        lines.append(' '.join(map(str,(len(times),*sorted(times)))))
    lines.append(str(len(inventories)))
    for case in inventories:
        lines.append(str(len(case)))
        lines.extend(' '.join(map(str,r)) for r in case)
    return ('\n'.join(lines)+'\n').encode()


def execute(directory,rows,cases):
    data=payload(rows,cases)
    occurrence=literal_times(rows,83)
    (directory/'jobs').write_bytes(data)
    docker(directory,'/w/many','jobs','out',timeout=920)
    lines=iter((directory/'out').read_text().splitlines())
    shapes=[]
    for _ in range(int(next(lines))):
        l,k,total,finished=map(int,next(lines).split())
        shapes.append(dict(length=l,heads=k,masks=total,complete=bool(finished)))
    results=[]
    for i,case in enumerate(cases):
        index,status,nodes=map(int,next(lines).split())
        assert index==i
        rec=dict(index=index,types=case,status=('NO','FIT','CAP','UNRUN')[status],nodes=nodes)
        if status==1:
            witness=[]
            for _ in range(sum(r[2] for r in case)):
                length,mask,*deck=map(int,next(lines).split())
                heads=[k for k in range(length) if mask&(1<<k)]
                assert check(occurrence,deck,heads)
                witness.append(dict(deck=deck,heads=heads))
            assert sorted(c for p in witness for c in p['deck'])==list(range(83))
            seen=Counter((len(p['deck']),len(p['heads'])) for p in witness)
            assert seen==Counter({(l,k):m for l,k,m in case})
            rec.update(witness=witness,witness_sha256=sha256(json.dumps(witness).encode()).hexdigest())
        results.append(rec)
    assert next(lines,None) is None
    return dict(types=shapes,trials=results,input_sha256=sha256(data).hexdigest())


def main():
    blob=(HERE.parent.parent/'data'/'corpus.json').read_bytes()
    full=json.loads(blob)['full']
    assert sum(map(len,full.values()))==1036
    source=(HERE/'join.cpp').read_text()
    assert source.count('int main(')==1
    contents=source.replace('int main(','int single_inventory_main(')
    anchor='            auto& layout=p.layouts[m];'
    assert anchor in contents
    contents=contents.replace(anchor,'            if (Clock::now()>=deadline) return 2;\n'+anchor)
    executable=(contents+'\n'+(HERE/'many.inc').read_text()).encode()
    base=(HERE/'result.json').read_bytes()
    actual=json.loads(base)
    audit=(HERE/'audit.json').read_bytes()
    scanned=json.loads(audit)
    assert scanned['receipts'][0]==sha256(base).hexdigest()
    items=[(e['offset'],e['inventories']) for e in scanned['optimal_inventory_checks']]
    assert [len(v) for _,v in items]==[217,33]
    plant=actual['controls'][0]
    counts=Counter((len(p['deck']),len(p['heads'])) for p in plant['pools'])
    observed=[]
    with TemporaryDirectory(prefix='eyes-multi-inventory-') as work:
        home=Path(work)
        (home/'orbit.cpp').write_bytes((HERE/'orbit.cpp').read_bytes())
        (home/'many.cpp').write_bytes(executable)
        docker(home,'g++','-std=c++17','-O3','-Wall','many.cpp','-o','many',timeout=45)

        def request(name,rows,inv):
            local=home/name
            local.mkdir()
            shutil.copyfile(home/'many',local/'many')
            return execute(local,rows,inv)

        controls=request('plant',plant['rows'],[[(*p,m) for p,m in counts.items()]])
        assert controls['trials'][0]['status']=='FIT'
        print('cached full-cover positive passed',flush=True)
        with ThreadPoolExecutor(max_workers=2) as pool:
            tasks={pool.submit(request,f'raw{s}',[r[s:] for r in full.values()],inv):s
                   for s,inv in items}
            for complete in as_completed(tasks):
                n=tasks[complete]
                r=complete.result()
                print('frame',n,Counter(k['status'] for k in r['trials']),flush=True)
                observed.append(dict(offset=n,**r))
    answer=dict(corpus_sha256=sha256(blob).hexdigest(),inventory_audit_sha256=sha256(audit).hexdigest(),
                driver_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                generated_sha256=sha256(executable).hexdigest(),controls=controls,
                queries=sorted(observed,key=lambda x:x['offset']))
    (HERE/'many.json').write_text(json.dumps(answer,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
