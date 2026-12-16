import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
sys.path.insert(0,str(BASE/'omit_prev_rank_transient'))
from run import CORPUS_JSON, IMAGE, sha


def trace(rule,word,orientation):
    deck=list(range(83))
    previous=[0,82] if orientation else [82,0]
    rows=[[],[]]
    for rank in word:
        slots=[rank+(rank>=deck.index(c)) for c in previous]
        assert slots[0]!=slots[1] and 0<=rank<rule['K']
        previous=[deck[j] for j in slots]
        for row,c in zip(rows,previous):
            row.append(c)
        s=rule['stride']
        deck=[deck[i] for i in rule['trigger']] if rank==0 else deck[s:]+deck[:s]
    return rows


def main():
    raw=CORPUS_JSON.read_bytes()
    original=(HERE/'result.json').read_bytes()
    baseline=json.loads(original)
    assert sha(raw)==baseline['corpus_sha256']
    full=json.loads(raw)['full']
    assert sum(map(len,full.values()))==1036
    a,b=(full['W1'][33:66],full['W1'][63:96])
    rule=next(x['rule'] for x in baseline['records'] if x['rule']['label']=='REV_TAIL|s1|K37')
    long_synthetic=trace(rule,[0]*19,1)
    cases=[dict(tag='long_positive',rule=rule,rows=long_synthetic,expected=1)]
    lookup={r['rule']['label']:r for r in baseline['records']}
    for label in ('REV_TAIL|s1|K37','INV83|s1|K37','milk_a_post|s1|K37',
                  'MONGEAN|s37|K37','piles3_post|s37|K37'):
        r=lookup[label]
        m=r['bounds']['W1S']['max_local']
        cases.extend([dict(tag=f'ref_{m}_{status}',rule=r['rule'],rows=[a[:length],b[:length]],expected=status)
                      for length,status in ((m,1),(m+1,0))])
    for rec in baseline['records']:
        if not rec['bounds']['W1S']['complete']:
            assert max(rec['bounds']['H5']['cuts'])<=1
            cases.append(dict(tag='capped',rule=rec['rule'],rows=[a[:19],b[:19]]))
    assert sum(c['tag']=='capped' for c in cases)==18
    words=[str(len(cases))]
    for c in cases:
        r=c['rule']
        words.append(' '.join(map(str,(len(c['rows'][0]),r['K'],r['stride'],*r['trigger'],*c['rows'][0],*c['rows'][1]))))
    given=('\n'.join(words)+'\n').encode()
    src=(HERE/'local.cpp').read_bytes()
    with tempfile.TemporaryDirectory(prefix='eyes-local-repeat-') as folder:
        temp=Path(folder)
        (temp/'local.cpp').write_bytes(src)
        (temp/'work').write_bytes(given)

        def docker(command,timeout):
            subprocess.run(['docker','run','--rm','--cpus=8','--mount',f'type=bind,source={temp},target=/w',
                            '-w','/w','--entrypoint',command[0],IMAGE,*command[1:]],
                           capture_output=True,check=True,timeout=timeout)

        docker(['g++','-std=c++17','-O3','-fopenmp','-Wall','local.cpp','-o','local'],50)
        docker(['/w/local','work','out'],60)
        output=(temp/'out').read_bytes()
    (HERE/'local.txt').write_bytes(output)
    for row,case in zip(output.decode().splitlines(),cases,strict=True):
        number,status,depth,nodes,orientation,*word=map(int,row.split())
        assert case is cases[number]
        if 'expected' in case:
            assert case['expected']==status
        if status==1:
            observed=trace(case['rule'],word,orientation)
            assert all(len(x)==depth and len(set(x))==len(set(y))==len(set(zip(x,y)))
                       for x,y in zip(observed,case['rows']))
        case.update(status=status,depth=depth,nodes=nodes,orientation=orientation,witness=word)
    result=dict(corpus_sha256=sha(raw),prior_sha256=sha(original),cpp_sha256=sha(src),
                source_sha256=sha(Path(__file__).read_bytes()),native_input_sha256=sha(given),
                native_output_sha256=sha(output),cases=cases)
    (HERE/'local.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    tally={}
    for c in cases:
        if c['tag']=='capped':
            tally[c['status']]=tally.get(c['status'],0)+1
            print(c['rule']['label'],c['status'],c['depth'],c['nodes'],flush=True)
    print('18 prior capped local cases',tally,flush=True)


if __name__=='__main__':
    main()
