from concurrent.futures import ThreadPoolExecutor, as_completed
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
from random import Random
import shutil
import sys
from tempfile import TemporaryDirectory

from probe import HERE, WINDOWS, components, observations
sys.path.insert(0,str(HERE.parent/'clock_head_cover'))
from run_cover import docker

TESTS,SECONDS=400_000_000,55


def constraints(rows, n, edges):
    occ=observations(rows,n)
    used=set()
    groups=[]
    for group,period in components(edges):
        assert period%n==0 and len({d%n for _,d in group})==len(group)
        groups.append([(c,d%n) for c,d in group])
        used.update(c for c,_ in group)
    groups.extend([(c,0)] for c in range(n) if c not in used)
    return occ,groups


def encode(queries):
    lines=[str(len(queries))]
    for rows,n,edges,cap in queries:
        occ,groups=constraints(rows,n,edges)
        lines.append(f'{n} {cap} {len(groups)}')
        for times in occ:
            reduced=sorted({t%n for t in times})
            lines.append(' '.join(map(str,(len(reduced),*reduced))))
        for group in groups:
            lines.append(' '.join([str(len(group)),*(str(x) for pair in group for x in pair)]))
    return ('\n'.join(lines)+'\n').encode()


def run(directory,jobs):
    data=encode(jobs)
    (directory/'jobs').write_bytes(data)
    docker(directory,'/w/lift','jobs','out',TESTS,SECONDS,timeout=SECONDS*len(jobs)+40)
    results=[]
    for (rows,n,edges,cap),line in zip(jobs,(directory/'out').read_text().splitlines(),strict=True):
        width,status,nodes,tests,*ranks=map(int,line.split())
        assert width==cap
        result=dict(cap=cap,status=('NO','FIT','CAP')[status],nodes=nodes,tests=tests)
        if status==1:
            assert sorted(ranks)==list(range(n))
            assert all((ranks[b]-ranks[a]-d)%n==0 for a,b,d in edges)
            heads=[[(ranks[label]-t)%n for t,label in enumerate(row)] for row in rows]
            used=len({h for word in heads for h in word})
            assert used<=cap
            for word,row in zip(heads,rows):
                deck=[ranks.index(rank) for rank in range(n)]
                for head,wanted in zip(word,row):
                    assert deck[head]==wanted
                    deck=deck[1:]+deck[:1]
            result.update(used=used,heads=heads,ranks=ranks,
                          chart_sha256=sha256(bytes(ranks)).hexdigest())
        else:
            assert not ranks
        results.append(result)
    return results,sha256(data).hexdigest()


def small():
    rng=Random(1231030)
    cases=[]
    for _ in range(65):
        n=rng.randrange(3,7)
        deck=rng.sample(range(n),n)
        right=deck[1:]+deck[:1]
        edges=[(deck[x],right[x],1) for x in rng.sample(range(n),rng.randrange(1,n))]
        rows=[[rng.randrange(n) for _ in range(rng.randrange(2,10))] for _ in range(3)]
        cap=rng.randrange(1,n+1)
        known=any(all((p[y]-p[x]-d)%n==0 for x,y,d in edges)
                  and len({(p[c]-t)%n for row in rows for t,c in enumerate(row)})<=cap
                  for p in permutations(range(n)))
        cases.append(((rows,n,edges,cap),known))
    return cases


def plant(lengths,seed):
    rng=Random(seed)
    deck=rng.sample(range(83),83)
    heads=rng.sample(range(83),37)
    words=[[rng.choice(heads) for _ in range(l)] for l in lengths]
    words[4][42:76]=words[1][39:73]
    rows=[[deck[(h+t)%83] for t,h in enumerate(row)] for row in words]
    edges=[(x,y,3) for x,y in zip(rows[1][39:73],rows[4][42:76])]
    return dict(rows=rows,edges=edges,code_words=words,deck=deck,
                deck_sha256=sha256(bytes(deck)).hexdigest())


def main():
    corpus=(HERE.parent.parent/'data'/'corpus.json').read_bytes()
    full=json.loads(corpus)['full']
    assert len(full)==9 and sum(map(len,full.values()))==1036
    earlier=(HERE/'result.json').read_bytes()
    bounds=json.loads(earlier)
    assert sha256(corpus).hexdigest()==bounds['corpus_sha256']
    source=(HERE/'lift.cpp').read_bytes()
    tiny=small()
    control=plant(list(map(len,full.values())),1231041)
    output=[]
    with TemporaryDirectory(prefix='eyes-anchored-orbits-') as tmp:
        home=Path(tmp)
        (home/'lift.cpp').write_bytes(source)
        docker(home,'g++','-std=c++17','-O3','-Wall','lift.cpp','-o','lift',timeout=45)
        tiny_results,tiny_hash=run(home,[r for r,_ in tiny])
        assert all(r['status']==('FIT' if known else 'NO')
                   for r,(_,known) in zip(tiny_results,tiny,strict=True))
        r,controls_hash=run(home,[(control['rows'],83,control['edges'],37)])
        assert r[0]['status']=='FIT'
        control['recovery']=r[0]
        print('control',r[0]['used'],r[0]['nodes'],'tiny',len(tiny),flush=True)

        def test(case):
            offset,window=case['offset'],case['window']
            folder=home/f'{window}_{offset}'
            folder.mkdir()
            shutil.copyfile(home/'lift',folder/'lift')
            a,i,b,j,length=WINDOWS[window]
            edges=[(s,t,j-i) for s,t in zip(full[a][i:i+length],full[b][j:j+length])]
            rows=[row[offset:] for row in full.values()]
            base=case['cases'][0]['minima'][1]
            probes=[]

            def query(width):
                result,inputs=run(folder,[(rows,83,edges,width)])
                result=result[0]|dict(input_sha256=inputs)
                probes.append(result)
                print(offset,window,width,result['status'],result.get('used'),flush=True)
                return result

            first=query(64)
            if first['status']=='NO':
                base=65
            upper=first.get('used')
            if upper is not None and base<upper:
                adjusted=query(base)
                if adjusted['status']=='NO':
                    base+=1
                elif adjusted['status']=='FIT':
                    upper=adjusted['used']
                while base<upper and len(probes)<5:
                    midpoint=(base+upper-1)//2
                    if any(r['cap']==midpoint for r in probes):
                        break
                    new=query(midpoint)
                    if new['status']=='CAP':
                        break
                    if new['status']=='NO':
                        base=midpoint+1
                    else:
                        upper=new['used']
            return dict(offset=offset,window=window,lower=base,upper=upper,probes=probes)

        with ThreadPoolExecutor(max_workers=4) as pool:
            futures=[pool.submit(test,r) for r in bounds['trials'] if r['window'] in ('H2','H3')]
            for done in as_completed(futures):
                output.append(done.result())
    result=dict(corpus_sha256=sha256(corpus).hexdigest(),prior_sha256=sha256(earlier).hexdigest(),
                source_sha256=sha256(source).hexdigest(),driver_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                tiny_hash=tiny_hash,tiny=len(tiny),control_input_sha256=controls_hash,control=control,
                trials=sorted(output,key=lambda r:(r['offset'],r['window'])))
    (HERE/'lift.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
