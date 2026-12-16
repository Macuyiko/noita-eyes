import json
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'omit_prev_rank_transient'))
from run import CORPUS_JSON, IMAGE, sha


def main():
    raw=CORPUS_JSON.read_bytes()
    full=json.loads(raw)['full']
    assert sum(map(len,full.values()))==1036
    baseline=(HERE/'result.json').read_bytes()
    local=(HERE/'local.json').read_bytes()
    model,refs=map(json.loads,(baseline,local))
    assert model['corpus_sha256']==refs['corpus_sha256']==sha(raw)
    assert refs['prior_sha256']==sha(baseline)
    windows={'H5':(full['W1'][29:57],full['E2'][34:62]),
             'W1S':(full['W1'][33:66],full['W1'][63:96])}
    data=[]
    for rule in (r['rule'] for r in model['records']):
        for name,rows in windows.items():
            minimum=next(c for c in model['cuts'][name] if c>1)
            data.append((rule,[r[:minimum] for r in rows]))
    body=[str(len(data))]
    for r,rows in data:
        body.append(' '.join(map(str,(len(rows[0]),r['K'],r['stride'],*r['trigger'],*rows[0],*rows[1]))))
    given=('\n'.join(body)+'\n').encode()
    source=(HERE/'local.cpp').read_bytes()
    assert refs['cpp_sha256']==sha(source)
    with tempfile.TemporaryDirectory(prefix='eyes-cut-audit-') as work:
        p=Path(work)
        (p/'local.cpp').write_bytes(source)
        (p/'cases').write_bytes(given)

        def run(args,cap):
            subprocess.run(['docker','run','--rm','--cpus=8','--mount',
                            f'type=bind,source={p},target=/w','-w','/w',
                            '--entrypoint',args[0],IMAGE,*args[1:]],
                           capture_output=True,timeout=cap,check=True)

        run(['g++','-std=c++17','-O3','-fopenmp','-Wall','local.cpp','-o','local'],50)
        run(['/w/local','cases','output'],100)
        output=(p/'output').read_bytes()
    (HERE/'confirm.txt').write_bytes(output)
    counts=Counter()
    failures=[]
    for i,(line,query) in enumerate(zip(output.decode().splitlines(),data,strict=True)):
        index,status,depth,nodes,orient,*word=map(int,line.split())
        assert index==i
        if status:
            failures.append(dict(index=i,recipe=query[0]['label'],status=status,depth=depth,
                                 nodes=nodes,orientation=orient,word=word))
        counts[status]+=1
    rec=dict(corpus_sha256=sha(raw),baseline_sha256=sha(baseline),ref_sha256=sha(local),
             code_sha256=sha(source),runner_sha256=sha(Path(__file__).read_bytes()),
             input_sha256=sha(given),output_sha256=sha(output),status_counts=dict(counts),
             unresolved=failures)
    (HERE/'confirm.json').write_text(json.dumps(rec,indent=2)+'\n',encoding='utf-8')
    print(dict(counts),flush=True)


if __name__=='__main__':
    main()
