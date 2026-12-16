from concurrent.futures import ThreadPoolExecutor, as_completed
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
from random import Random
import shutil
import subprocess
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
IMAGE = 'eyes-kissat-proof-n859:latest'
TESTS, SECONDS = 350_000_000,65
STATUSES = ('NO','FIT','CAP')


def sets_for(rows,n):
    groups = [set() for _ in range(n)]
    for row in rows:
        for t,label in enumerate(row):
            groups[label].add(t%n)
    return [sorted(group) for group in groups]


def cover(shapes, ranks, modulus):
    return sorted({(rank-t)%modulus for shape,rank in zip(shapes,ranks) for t in shape})


def order(shapes):
    return sorted(range(len(shapes)),key=lambda c:(-len(shapes[c]),c))


def bytes_for(cases):
    lines = [str(len(cases))]
    for shapes,cap in cases:
        lines.append(f'{len(shapes)} {cap}')
        lines.extend(' '.join(map(str,(len(shape),*shape))) for shape in shapes)
    return ('\n'.join(lines)+'\n').encode()


def docker(directory,*args,timeout=100):
    return subprocess.run(['docker','run','--rm','--cpus=1',
                           '--mount',f'type=bind,source={directory},target=/w','-w','/w',
                           '--entrypoint',args[0],IMAGE,*map(str,args[1:])],
                          check=True,timeout=timeout)


def run(directory,cases,mode=0,seconds=SECONDS,max_tests=TESTS):
    content = bytes_for(cases)
    (directory/'jobs').write_bytes(content)
    docker(directory,'/w/cover','jobs','out',max_tests,seconds,mode,
           timeout=35+seconds*max(1,sum(w>=0 for _,w in cases)))
    out = iter((directory/'out').read_text().splitlines())
    output = []
    for shapes,cap in cases:
        n = len(shapes)
        result = {}
        if mode==0:
            minimum,tally,*values = map(int,next(out).split())
            group = order(shapes)[:len(values)]
            assert len(set(values))==len(values) and values[0]==0
            assert len(cover([shapes[x] for x in group],values,n))==minimum
            result.update(minimum=minimum,assignments=tally,labels=group,subset_ranks=values)
        if mode==1 or cap>=0:
            width,status,nodes,tests,*ranks = map(int,next(out).split())
            assert width==cap
            if status==1:
                assert sorted(ranks)==list(range(n))
                read = cover(shapes,ranks,n)
                assert len(read)<=cap
                result.update(ranks=ranks,heads=read)
            else:
                assert not ranks
            result.update(cap=width,status=STATUSES[status],nodes=nodes,tests=tests)
        output.append(result)
    assert next(out,None) is None
    return output,sha256(content).hexdigest()


def tiny_fixtures():
    rng = Random(1229001)
    fixtures = []
    for _ in range(80):
        n = rng.choice((4,5,6))
        rows = [[rng.randrange(n) for _ in range(rng.randrange(2,10))] for _ in range(3)]
        shapes = sets_for(rows,n)
        cap = rng.randrange(1,n+1)
        group = order(shapes)[:5]
        best = min(len(cover([shapes[x] for x in group],p,n))
                   for p in permutations(range(n),len(group)))
        full = any(len(cover(shapes,p,n))<=cap for p in permutations(range(n)))
        fixtures.append(dict(rows=rows,shapes=shapes,cap=cap,minimum=best,fit=full))
    return fixtures


def plant(lengths,width,seed):
    rng = Random(seed)
    key = rng.sample(range(83),83)
    heads = rng.sample(range(83),width)
    words = [[rng.choice(heads) for _ in range(n)] for n in lengths]
    rows = [[key[(head+t)%83] for t,head in enumerate(row)] for row in words]
    return dict(width=width,key=key,key_sha256=sha256(bytes(key)).hexdigest(),
                heads=heads,words=words,rows=rows)


def replay(rows,result):
    rank = result['ranks']
    deck = [rank.index(r) for r in range(len(rank))]
    codes = [[(rank[c]-t)%len(rank) for t,c in enumerate(row)] for row in rows]
    for original,word in zip(rows,codes):
        rotated = deck.copy()
        actual = []
        for k in word:
            actual.append(rotated[k])
            rotated = rotated[1:]+rotated[:1]
        assert actual==original
    assert sorted({c for row in codes for c in row})==result['heads']
    return sha256(bytes(rank)).hexdigest()


def main():
    blob = (HERE.parent.parent/'data'/'corpus.json').read_bytes()
    corpus = json.loads(blob)
    raw = [corpus['full'][label] for label in corpus['names']]
    assert len(raw)==9 and sum(map(len,raw))==1036
    framed = [[row[offset:] for row in raw] for offset in (0,1)]
    source = (HERE/'cover.cpp').read_bytes()
    tiny = tiny_fixtures()
    controls = [plant(list(map(len,rows)),cap,1229004+k)
                for k,(rows,cap) in enumerate(zip(framed,(26,41)))]
    results = []
    with TemporaryDirectory(prefix='eyes-head-cover-') as tmp:
        home = Path(tmp)
        (home/'cover.cpp').write_bytes(source)
        docker(home,'g++','-std=c++17','-O3','-Wall','cover.cpp','-o','cover')
        checks,tiny_hash = run(home,[(x['shapes'],x['cap']) for x in tiny],seconds=2)
        for wanted,got in zip(tiny,checks,strict=True):
            assert wanted['minimum']==got['minimum']
            assert got['status']==('FIT' if wanted['fit'] else 'NO')
        dense,dense_hash = run(home,[(sets_for(rows,83),-1) for rows in framed])
        print('dense',dense,flush=True)

        def query(id_,rows,width):
            local = home/id_
            local.mkdir()
            shutil.copyfile(home/'cover',local/'cover')
            res,input_hash = run(local,[(sets_for(rows,83),width)],mode=1)
            out = res[0]
            if out['status']=='FIT':
                out['key_sha256'] = replay(rows,out)
            return out|dict(input_sha256=input_hash)

        with ThreadPoolExecutor(max_workers=6) as pool:
            plants = [pool.submit(query,f'plant{k}',p['rows'],p['width'])
                      for k,p in enumerate(controls)]
            for p,pending in zip(controls,plants,strict=True):
                p['result'] = pending.result()
                print('plant',p['width'],p['result']['status'],p['result']['nodes'],flush=True)
            if all(p['result']['status']=='FIT' for p in controls):
                queries = {pool.submit(query,f'eyes{offset}_{cap}',framed[offset],cap):offset
                           for offset,r in enumerate(dense)
                           for cap in range(r['minimum'],r['minimum']+3)}
                for pending in as_completed(queries):
                    out = pending.result()|{'offset':queries[pending]}
                    print(out['offset'],out['cap'],out['status'],out['nodes'],out['tests'],flush=True)
                    results.append(out)
    record = dict(corpus_sha256=sha256(blob).hexdigest(),source_sha256=sha256(source).hexdigest(),
                  runner_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                  tiny_input_sha256=tiny_hash,tiny=len(tiny),calibration=controls,
                  dense_input_sha256=dense_hash,dense=dense,trials=sorted(results,key=lambda r:(r['offset'],r['cap'])),
                  config=dict(seconds=SECONDS,tests=TESTS,workers=6))
    (HERE/'result.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
