from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from run_cover import HERE, bytes_for, cover, docker, replay, sets_for


def main():
    previous=(HERE/'result.json').read_bytes()
    source=(HERE.parent.parent/'data'/'corpus.json').read_bytes()
    cargo=json.loads(source)
    raw=[cargo['full'][name] for name in cargo['names']]
    assert sum(map(len,raw))==1036
    receipt=json.loads(previous)
    assert receipt['corpus_sha256']==sha256(source).hexdigest()
    controls=receipt['calibration'][1]['rows']
    rows=[raw,[r[1:] for r in raw],controls]
    shapes=[sets_for(r,83) for r in rows]
    inputs=bytes_for([(q,-1) for q in shapes])
    bodies={name:(HERE/name).read_bytes() for name in ('cover.cpp','witness.cpp')}
    assert receipt['source_sha256']==sha256(bodies['cover.cpp']).hexdigest()
    with TemporaryDirectory(prefix='eyes-head-witness-') as temp:
        local=Path(temp)
        for name,body in bodies.items():
            (local/name).write_bytes(body)
        docker(local,'g++','-std=c++17','-O3','-Wall','witness.cpp','-o','witness',timeout=60)
        (local/'jobs').write_bytes(inputs)
        docker(local,'/w/witness','jobs','out',1229008,timeout=110)
        outcome=(local/'out').read_text().splitlines()
    ways=[]
    for idx,(line,shape,expected) in enumerate(zip(outcome,shapes,rows,strict=True)):
        greedy,allowed,attempts,*ranks=map(int,line.split())
        assert sorted(ranks)==list(range(83))
        head=cover(shape,ranks,83)
        assert len(head)<=allowed<=greedy
        result=dict(label=('raw0','raw1','plant41')[idx],greedy=greedy,allowed=allowed,
                    attempts=attempts,ranks=ranks,heads=head)
        result['key_sha256']=replay(expected,result)
        print(result['label'], 'greedy',greedy, 'used',len(head),flush=True)
        ways.append(result)
    rec=dict(corpus_sha256=sha256(source).hexdigest(),prior_sha256=sha256(previous).hexdigest(),
             driver_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
             cpp_sha256=sha256(bodies['witness.cpp']).hexdigest(),
             input_sha256=sha256(inputs).hexdigest(),witnesses=ways)
    (HERE/'witness.json').write_text(json.dumps(rec,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
