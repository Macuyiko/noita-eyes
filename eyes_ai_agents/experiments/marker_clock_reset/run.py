from concurrent.futures import ThreadPoolExecutor,as_completed
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import shutil
import sys
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent
FROZEN=HERE.parent/'clock_head_cover'
sys.path.insert(0,str(FROZEN))
from run_cover import bytes_for,cover,docker,run as rank_search,tiny_fixtures

MARKERS=((0,),(27,),(0,27))
WIDTHS=(41,46,50)
TESTS,SECONDS=2_000_000_000,65


def shapes(rows,markers,n=83):
    ordinary=[c for c in range(n) if c not in markers]
    index={c:i for i,c in enumerate(ordinary)}
    observed=[set() for _ in ordinary]
    cuts=[]
    for i,row in enumerate(rows):
        t=0
        for at,c in enumerate(row):
            if c in markers:
                cuts.append((i,at,c,t))
                t=0
            else:
                observed[index[c]].add(t%len(ordinary))
                t+=1
    return ordinary,[sorted(p) for p in observed],cuts


def physical(rows,markers,ranks,heads):
    allowed,masks,_=shapes(rows,markers)
    n=len(allowed)
    assert sorted(ranks)==list(range(n))
    assert set(cover(masks,ranks,n))==set(heads)
    base=[allowed[ranks.index(i)] for i in range(n)]
    rank={c:r for c,r in zip(allowed,ranks)}
    for row in rows:
        deck=base.copy()
        phase=0
        seen=[]
        for c in row:
            if c in markers:
                seen.append(c)
                deck=base.copy()
                phase=0
            else:
                head=(rank[c]-phase)%n
                assert head in heads
                seen.append(deck[head])
                deck=deck[1:]+deck[:1]
                phase+=1
        assert seen==row
    return sha256(bytes(base)).hexdigest()


def plant(lengths,markers,width,seed):
    rng=Random(seed)
    deck=[c for c in range(83) if c not in markers]
    rng.shuffle(deck)
    heads=rng.sample(range(len(deck)),width)
    rows=[]
    trace=[]
    for n in lengths:
        word=[]
        phase=0
        row=[]
        for _ in range(n):
            if rng.random()<0.018:
                m=rng.choice(markers)
                word.append([1,m])
                row.append(m)
                phase=0
            else:
                h=rng.choice(heads)
                word.append([0,h])
                row.append(deck[(h+phase)%len(deck)])
                phase+=1
        rows.append(row)
        trace.append(word)
    assert set(c for row in rows for c in row)==set(range(83))
    return dict(markers=markers,rows=rows,trace=trace,deck=deck,head_set=heads,
                width=width,key_sha256=sha256(bytes(deck)).hexdigest(),
                trace_sha256=sha256(json.dumps(trace).encode()).hexdigest())


def main():
    source=(HERE.parent.parent/'data'/'corpus.json').read_bytes()
    corpus=json.loads(source)
    raw=[corpus['full'][name] for name in corpus['names']]
    assert len(raw)==9 and sum(map(len,raw))==1036
    exact=(FROZEN/'cover.cpp').read_bytes()
    heuristic=(FROZEN/'witness.cpp').read_bytes()
    known=json.loads((FROZEN/'result.json').read_bytes())
    assert known['source_sha256']==sha256(exact).hexdigest()
    fixtures=[plant(list(map(len,raw)),(0,),26,1232007),
              plant([len(row)-1 for row in raw],(0,27),37,1232008)]
    trials=[]
    with TemporaryDirectory(prefix='eyes-marker-reset-') as temp:
        base=Path(temp)
        for name,body in [('cover.cpp',exact),('witness.cpp',heuristic)]:
            (base/name).write_bytes(body)
        docker(base,'g++','-std=c++17','-O3','-Wall','cover.cpp','-o','cover',timeout=55)
        docker(base,'g++','-std=c++17','-O3','-Wall','witness.cpp','-o','witness',timeout=55)
        tiny=tiny_fixtures()
        checked,tiny_hash=rank_search(base,[(r['shapes'],r['cap']) for r in tiny],seconds=2)
        assert all(r['status']==('FIT' if x['fit'] else 'NO') and r['minimum']==x['minimum']
                   for r,x in zip(checked,tiny,strict=True))
        for f in fixtures:
            _,mask,_=shapes(f['rows'],f['markers'])
            fit,key=rank_search(base,[(mask,f['width'])],mode=1,seconds=SECONDS,max_tests=TESTS)
            assert fit[0]['status']=='FIT'
            f['fit']=fit[0]|dict(input_sha256=key)
            f['fit']['key_sha256']=physical(f['rows'],f['markers'],fit[0]['ranks'],fit[0]['heads'])
            print('plant',f['width'],fit[0]['nodes'],flush=True)

        def query(offset,markers):
            local=base/(f'raw{offset}_'+'_'.join(map(str,markers)))
            local.mkdir()
            for executable in ('cover','witness'):
                shutil.copyfile(base/executable,local/executable)
            original=[row[offset:] for row in raw]
            chars,patterns,cuts=shapes(original,markers)
            n=len(chars)
            lower,dense_hash=rank_search(local,[(patterns,-1)])
            found=[]
            for total in WIDTHS:
                fits,key=rank_search(local,[(patterns,total-len(markers))],mode=1,
                                     seconds=SECONDS,max_tests=TESTS)
                fit=fits[0]|dict(total_cap=total,input_sha256=key)
                if fit['status']=='FIT':
                    fit['key_sha256']=physical(original,markers,fit['ranks'],fit['heads'])
                found.append(fit)
            req=bytes_for([(patterns,-1)])
            (local/'jobs').write_bytes(req)
            docker(local,'/w/witness','jobs','out',1232030,timeout=60)
            best,reduced,effort,*chart=map(int,(local/'out').read_text().split())
            support=cover(patterns,chart,n)
            assert len(support)<=reduced<=best
            candidate=dict(total_codes=len(support)+len(markers),greedy=best,attempts=effort,
                           ranks=chart,heads=support,key_sha256=physical(original,markers,chart,support))
            return dict(offset=offset,markers=markers,cuts=cuts,dense=lower[0],dense_input_sha256=dense_hash,
                        trials=found,witness=candidate)

        with ThreadPoolExecutor(max_workers=6) as pool:
            tasks=[pool.submit(query,i,m) for i in (0,1) for m in MARKERS]
            for resolved in as_completed(tasks):
                receipt=resolved.result()
                print(receipt['offset'],receipt['markers'],
                      [(x['total_cap'],x['status']) for x in receipt['trials']],
                      'upper',receipt['witness']['total_codes'],flush=True)
                trials.append(receipt)
    result=dict(corpus_sha256=sha256(source).hexdigest(),code_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                cover_sha256=sha256(exact).hexdigest(),witness_sha256=sha256(heuristic).hexdigest(),
                tiny=len(tiny),tiny_sha256=tiny_hash,calibration=fixtures,
                tests=TESTS,seconds=SECONDS,trials=sorted(trials,key=lambda r:(r['offset'],r['markers'])))
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
