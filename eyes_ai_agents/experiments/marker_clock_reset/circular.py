from concurrent.futures import ThreadPoolExecutor,as_completed
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import shutil
from tempfile import TemporaryDirectory

from compare import TESTS,SECONDS
from run import FROZEN, HERE, docker, rank_search


def phases(row,marks):
    final=max((i for i,c in enumerate(row) if c in marks),default=len(row)-1)
    pos=len(row)-1-final
    result=[]
    for c in row:
        if c in marks:
            result.append(None)
            pos=0
        else:
            result.append(pos)
            pos+=1
    return result


def times(rows,markers):
    ordinal={c:i for i,c in enumerate(x for x in range(83) if x not in markers)}
    occ=[set() for _ in ordinal]
    start=[]
    for row in rows:
        offsets=phases(row,markers)
        start.append(offsets[0])
        for c,t in zip(row,offsets):
            if t is not None:
                occ[ordinal[c]].add(t%len(ordinal))
    return [sorted(x) for x in occ],start


def replay(rows,markers,receipt):
    allowed=[c for c in range(83) if c not in markers]
    ranks=receipt['ranks']
    assert sorted(ranks)==list(range(len(allowed)))
    deck=[allowed[ranks.index(i)] for i in range(len(allowed))]
    by_label={c:i for i,c in enumerate(deck)}
    seen=set()
    for row in rows:
        active=phases(row,markers)
        output=[]
        for c,t in zip(row,active):
            if t is None:
                output.append(c)
            else:
                h=(by_label[c]-t)%len(deck)
                seen.add(h)
                output.append(deck[(t+h)%len(deck)])
        assert output==row
    assert seen==set(receipt['heads'])
    return sha256(bytes(deck)).hexdigest()


def fixture(lengths):
    rng=Random(1232039)
    markers=(0,27)
    deck=rng.sample([v for v in range(83) if v not in markers],81)
    heads=rng.sample(range(81),37)
    rows,keys=[],[]
    for p,n in enumerate(lengths):
        row=[-1]*n
        for k in range(p%3):
            at=rng.randrange(2,n-1)
            while row[at]!=-1:
                at=rng.randrange(2,n-1)
            row[at]=markers[(p+k)%2]
        used=[]
        for i,t in enumerate(phases(row,markers)):
            if t is None:
                used.append(None)
                continue
            h=rng.choice(heads)
            row[i]=deck[(h+t)%81]
            used.append(h)
        rows.append(row)
        keys.append(used)
    assert set(c for q in rows for c in q)==set(range(83))
    return dict(rows=rows,markers=markers,deck=deck,heads=heads,words=keys,
                deck_sha256=sha256(bytes(deck)).hexdigest(),
                words_sha256=sha256(json.dumps(keys).encode()).hexdigest())


def main():
    raw=(HERE.parent.parent/'data'/'corpus.json').read_bytes()
    full=json.loads(raw)['full']
    assert len(full)==9 and sum(map(len,full.values()))==1036
    previous=(HERE/'compare.json').read_bytes()
    earlier=json.loads(previous)
    assert earlier['corpus_sha256']==sha256(raw).hexdigest()
    assert all(c['status']=='NO' for c in earlier['trials'])
    source=(FROZEN/'cover.cpp').read_bytes()
    control=fixture(list(map(len,full.values())))
    observed=[]
    with TemporaryDirectory(prefix='eyes-marker-circular-') as work:
        root=Path(work)
        (root/'cover.cpp').write_bytes(source)
        docker(root,'g++','-std=c++17','-O3','-Wall','cover.cpp','-o','cover',timeout=50)
        cards,start=times(control['rows'],control['markers'])
        fitted,hashed=rank_search(root,[(cards,len(control['heads']))],mode=1,
                                seconds=SECONDS,max_tests=TESTS)
        assert fitted[0]['status']=='FIT'
        control['result']=fitted[0]|dict(input_sha256=hashed,initial_phase=start)
        control['result']['key_sha256']=replay(control['rows'],control['markers'],fitted[0])
        print('circular plant',len(fitted[0]['heads']),fitted[0]['nodes'],flush=True)

        def task(r):
            marks,s=r['markers'],r['offset']
            files=root/(str(s)+'_'+'_'.join(map(str,marks)))
            files.mkdir()
            shutil.copyfile(root/'cover',files/'cover')
            rows=[row[s:] for row in full.values()]
            occ,phase=times(rows,marks)
            result,k=rank_search(files,[(occ,52-len(marks))],mode=1,seconds=SECONDS,max_tests=TESTS)
            out=result[0]|dict(offset=s,markers=marks,input_sha256=k,initial_phase=phase,total_cap=52)
            if out['status']=='FIT':
                out['key_sha256']=replay(rows,marks,out)
            return out

        with ThreadPoolExecutor(max_workers=6) as pool:
            tasks=[pool.submit(task,r) for r in earlier['trials']]
            for f in as_completed(tasks):
                record=f.result()
                observed.append(record)
                print(record['offset'],record['markers'],record['status'],record['tests'],flush=True)
    result=dict(corpus_sha256=sha256(raw).hexdigest(),prior_sha256=sha256(previous).hexdigest(),
                driver_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                source_sha256=sha256(source).hexdigest(),control=control,
                trials=sorted(observed,key=lambda r:(r['offset'],r['markers'])))
    (HERE/'circular.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
