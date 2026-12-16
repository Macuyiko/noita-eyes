from concurrent.futures import ThreadPoolExecutor, as_completed
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
from random import Random
import shutil
import sys
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'clock_head_cover'))
from run_cover import docker

NODES,SECONDS,MAX_LENGTH=40_000_000,35,22


def literal_times(rows,n):
    occ=[set() for _ in range(n)]
    for row in rows:
        for t,c in enumerate(row):
            occ[c].add(t)
    return occ


def serialize(cases):
    lines=[str(len(cases))]
    for occ,l in cases:
        lines.append(f'{len(occ)} {l}')
        for shape in occ:
            times=sorted({t%l for t in shape})
            lines.append(' '.join(map(str,[len(times),*times])))
    return ('\n'.join(lines)+'\n').encode()


def check(occ,witness,heads):
    k=len(witness)
    assert len(set(witness))==k
    return {(r-t)%k for r,c in enumerate(witness) for t in occ[c]}<=set(heads)


def run(where,cases):
    file=serialize(cases)
    (where/'cases').write_bytes(file)
    docker(where,'/w/orbit','cases','out',NODES,SECONDS,timeout=30+SECONDS*len(cases))
    answer=[]
    for (occ,l),row in zip(cases,(where/'out').read_text().splitlines(),strict=True):
        length,bound,status,visits,canonical,head_mask,*witness=map(int,row.split())
        assert l==length
        r=dict(length=l,lower=bound,status=('NO','FIT','CAP')[status],
               candidates=visits,canonical=canonical)
        if status==1:
            heads=[x for x in range(l) if head_mask&(1<<x)]
            assert len(heads)==bound and len(witness)==l and check(occ,witness,heads)
            r.update(heads=heads,labels_by_rank=witness)
        else:
            assert not head_mask and not witness
        answer.append(r)
    return answer,sha256(file).hexdigest()


def partition(minima,n,max_length):
    best=[(0,[])]+[(n+1,[]) for _ in range(n)]
    for t in range(1,n+1):
        best[t]=min((best[t-l][0]+minima[l],best[t-l][1]+[l])
                    for l in range(1,min(t,max_length)+1))
    return dict(maximum=max_length,lower=best[n][0],example_partition=best[n][1])


def tiny_cases():
    rng=Random(1230001)
    out=[]
    for _ in range(100):
        n=rng.randrange(3,8)
        l=rng.randrange(1,n+1)
        rows=[[rng.randrange(n) for _ in range(rng.randrange(3,10))] for _ in range(4)]
        occ=literal_times(rows,n)
        # Include only observed labels in an orbit; keep all n labels observed.
        occ=[times or {rng.randrange(10)} for times in occ]
        truth=min(len({(q-t)%l for q,c in enumerate(order) for t in occ[c]})
                  for order in permutations(range(n),l))
        out.append((occ,l,truth))
    return out


def plant(lengths,parts,seed):
    rng=Random(seed)
    assert sum(parts)==83
    deck=rng.sample(range(83),83)
    at=0
    pools=[]
    alphabet=[]
    for length in parts:
        chart=deck[at:at+length]
        heads=rng.sample(range(length),max(1,(2*length+4)//5))
        pools.append(dict(deck=chart,heads=heads))
        alphabet.extend((len(pools)-1,k) for k in heads)
        at+=length
    words=[[rng.choice(alphabet) for _ in range(N)] for N in lengths]
    rows=[[pools[p]['deck'][(h+t)%len(pools[p]['deck'])] for t,(p,h) in enumerate(row)]
          for row in words]
    assert len(set(c for row in rows for c in row))==83
    hashes={key:sha256(json.dumps(value).encode()).hexdigest() for key,value in
            [('pools',pools),('words',words),('rows',rows)]}
    return dict(pools=pools,words=words,rows=rows,hashes=hashes)


def main():
    data=(HERE.parent.parent/'data'/'corpus.json').read_bytes()
    corpus=json.loads(data)
    raw=[corpus['full'][n] for n in corpus['names']]
    assert len(raw)==9 and sum(map(len,raw))==1036
    framed=[[row[offset:] for row in raw] for offset in (0,1)]
    occs=[literal_times(rows,83) for rows in framed]
    calibration=tiny_cases()
    controls=[plant(list(map(len,framed[i])),parts,1230008+i)
              for i,parts in enumerate(([9,11,14,18,14,17],[2,3,5,7,8,10,22,5,21]))]
    source=(HERE/'orbit.cpp').read_bytes()
    tested=[]
    with TemporaryDirectory(prefix='eyes-short-orbits-') as temp:
        root=Path(temp)
        (root/'orbit.cpp').write_bytes(source)
        docker(root,'g++','-std=c++17','-O3','-Wall','orbit.cpp','-o','orbit',timeout=35)
        tiny,tiny_hash=run(root,[(o,l) for o,l,_ in calibration])
        assert all(r['status']=='FIT' and r['lower']==wanted for r,(_,_,wanted)
                   in zip(tiny,calibration,strict=True))

        def task(name,offset,occ,l):
            folder=root/f'{name}_{offset}_{l}'
            folder.mkdir()
            shutil.copyfile(root/'orbit',folder/'orbit')
            entries,input_hash=run(folder,[(occ,l)])
            return dict(offset=offset,input_sha256=input_hash,**entries[0])

        with ThreadPoolExecutor(max_workers=10) as pool:
            work=[]
            for i,p in enumerate(controls):
                occ=literal_times(p['rows'],83)
                limits={}
                for cage in p['pools']:
                    l=len(cage['deck'])
                    k=len(cage['heads'])
                    limits[l]=min(limits.get(l,k),k)
                    assert check(occ,cage['deck'],cage['heads'])
                for l in limits:
                    work.append((i,limits[l],pool.submit(task,'plant',i,occ,l)))
                p['tested']=[]
            for i,k,completed in work:
                record=completed.result()
                assert record['status']=='FIT' and record['lower']<=k
                controls[i]['tested'].append(record)
            print('physical controls and',len(tiny),'tiny comparisons passed',flush=True)
            jobs=[pool.submit(task,'target',i,occ,l) for i,occ in enumerate(occs)
                  for l in range(1,MAX_LENGTH+1)]
            for f in as_completed(jobs):
                r=f.result()
                tested.append(r)
                print(r['offset'],r['length'],r['lower'],r['status'],r['candidates'],flush=True)
    summaries=[]
    for off in (0,1):
        counts={r['length']:r['lower'] for r in tested if r['offset']==off}
        summaries.append([partition(counts,83,l) for l in range(1,MAX_LENGTH+1)])
    result=dict(corpus_sha256=sha256(data).hexdigest(),source_sha256=sha256(source).hexdigest(),
                code_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),tiny=len(tiny),
                tiny_sha256=tiny_hash,controls=controls,partitions=summaries,
                config=dict(candidates=NODES,seconds=SECONDS,workers=10),
                trials=sorted(tested,key=lambda r:(r['offset'],r['length'])))
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print([[r for r in group if r['maximum'] in (5,8,10,12,14,16,18,20,22)]
           for group in summaries],flush=True)


if __name__=='__main__':
    main()
