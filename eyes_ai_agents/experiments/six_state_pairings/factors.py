from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory

from run import HERE
sys.path.insert(0,str(HERE.parent/'clock_head_cover'))
from run_cover import docker

NODES=2_000_000


def encoded(jobs):
    data=[str(len(jobs))]
    data.extend(' '.join(map(str,(h,len(w),*w))) for h,w in jobs)
    return ('\n'.join(data)+'\n').encode()


def run(place,jobs):
    source=encoded(jobs)
    (place/'jobs').write_bytes(source)
    docker(place,'/w/factors','jobs','out',NODES,timeout=120)
    results=[tuple(map(int,row.split())) for row in (place/'out').read_text().splitlines()]
    assert len(results)==len(jobs)
    return results,sha256(source).hexdigest()


def main():
    source=(HERE.parent.parent/'data'/'corpus.json').read_bytes()
    full=json.loads(source)['full']
    assert len(full)==9 and sum(map(len,full.values()))==1036
    raw=(HERE/'result.json').read_bytes()
    old=json.loads(raw)
    assert old['corpus_sha256']==sha256(source).hexdigest()
    assert old['plant']['fit']['status']=='OPTIMAL'
    code=(HERE/'factors.cpp').read_bytes()
    record=[]
    with TemporaryDirectory(prefix='eyes-ring-factor-') as tmp:
        base=Path(tmp)
        (base/'factors.cpp').write_bytes(code)
        docker(base,'g++','-std=c++17','-O3','-Wall','factors.cpp','-o','factors',timeout=45)
        rng=Random(1233011)
        controls=[]
        for _ in range(160):
            row=rng.choice(old['plant']['rows'])
            start=rng.randrange(len(row)-25)
            controls.append((6,row[start:start+rng.randrange(3,25)]))
        truth,control_hash=run(base,controls)
        assert all(k==1 for k,_ in truth)
        for h in (6,8):
            jobs=[]
            key=[]
            for d in range(3,25):
                for name,row in full.items():
                    for pos in range(len(row)-d+1):
                        key.append((name,pos,d))
                        jobs.append((h,row[pos:pos+d]))
            checked,inputs=run(base,jobs)
            bad=[(label,pos,d,nodes) for (label,pos,d),(s,nodes) in zip(key,checked) if s==0]
            least=min((d for _,_,d,_ in bad),default=None)
            caps=[item for item,(s,_) in zip(key,checked) if s==2]
            item=dict(states=h,inputs_sha256=inputs,counts=Counter(k for k,_ in checked),
                      minimum_length=least,shortest=[b for b in bad if b[2]==least],
                      caps=caps)
            if least is None:
                remainder,full_hash=run(base,[(h,row) for row in full.values()])
                item.update(full=[[label,s,n] for label,(s,n) in zip(full,remainder)],
                            full_hash=full_hash)
            print(h,{k:v for k,v in item.items() if k not in ('shortest','caps')},
                  'earliest',item['shortest'][:2],flush=True)
            record.append(item)
    output=dict(corpus_sha256=sha256(source).hexdigest(),previous_sha256=sha256(raw).hexdigest(),
                source_sha256=sha256(code).hexdigest(),driver_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                control_sha256=control_hash,controls=len(truth),trials=record)
    (HERE/'factors.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
