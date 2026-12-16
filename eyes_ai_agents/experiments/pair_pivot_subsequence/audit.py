import hashlib
import importlib.util
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
DEPENDENCY=ROOT/'experiments/pair_cycle_shapes/audit.py'
spec=importlib.util.spec_from_file_location('independent_class_enumerator',DEPENDENCY)
A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A)
POOL=[1,2,14,27,28,32,35,36,39,48,52,58,82]


def scan(rows,selected,h):
    for p,row in enumerate(rows):
        previous=None
        for i in range(h,len(row)):
            eye=row[i]
            if eye in selected:
                continue
            if previous is not None and previous[1]==eye:
                return [p,previous[0],i,eye]
            previous=(i,eye)
    return None


def tiny():
    checked=0
    for n in range(3,14):
        heads=list(itertools.combinations(range(1,n),2))
        for word in itertools.product(heads,repeat=2):
            for directions in itertools.product((0,1),repeat=2):
                pos=list(range(n));out=[]
                for (i,j),direction in zip(word,directions):
                    pivot=pos.index(0);a=pos.index(i);b=pos.index(j)
                    out.append({a,b})
                    if direction==0:
                        pos[a]=0;pos[b]=i;pos[pivot]=j
                    else:
                        pos[b]=0;pos[pivot]=i;pos[a]=j
                assert out[0]!=out[1]
                checked+=1
    return checked


def main():
    d=json.loads((HERE/'result.json').read_bytes())
    for name,h in d['hashes'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==h
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    rows=[full[n] for n in A.NAMES];assert sum(map(len,rows))==1036
    sources=[]
    for name in ('pivot_inverse_lag','pair_aux_clock'):
        sources.extend(json.loads((ROOT/f'experiments/{name}/result.json').read_bytes())['controls'])
    datasets=[(rows,d['target'])]
    for saved,source in zip(d['controls'],sources):
        src=source['source']
        assert saved['seed']==src['seed'] and saved['source_sha256']==src['source_sha256']
        datasets.append((src['rows'],saved['results']))
    assert len(datasets)==9
    decisions=certificates=0
    for dataset_index,(rr,results) in enumerate(datasets):
        choices=A.auxsets(A.rawmaps(rr))
        for r in results:
            assert [s['auxiliary'] for s in r['records']]==choices
            survivors=[]
            for saved in r['records']:
                aux=set(saved['auxiliary']);witness=scan(rr,aux,r['payload_raw_offset'])
                assert witness==saved['witness']
                if witness is not None:
                    p,i,j,eye=witness
                    assert r['payload_raw_offset']<=i<j<len(rr[p])
                    assert rr[p][i]==rr[p][j]==eye and eye not in aux
                    assert all(c in aux for c in rr[p][i+1:j])
                    certificates+=1
                else:
                    survivors.append(saved['auxiliary'])
                decisions+=1
            assert len(survivors)==r['surviving_auxiliary_sets']
            if dataset_index:
                src=sources[dataset_index-1]['source']
                truth=src.get('auxiliary',sorted(src.get('normalized_wheel',[])))
                assert truth in survivors
            if dataset_index==0:
                assert survivors==[list(c) for c in itertools.combinations(POOL,5)]
                rejected=[s for s in r['records'] if s['witness'] is not None]
                assert len(rejected)==286
                assert all(s['witness']==[5,94,96,11] and {50,71}<=set(s['auxiliary']) for s in rejected)
        print('dataset',dataset_index,'choices',len(choices),'checked',flush=True)
    assert rows[5][94:97]==[11,71,11]
    report=dict(status='PASS',auxiliary_class_framings=decisions,raw_certificates=certificates,
                target_survivors_per_framing=1287,target_rejections_per_framing=286,
                tiny_two_step_mixed_orientation_words=tiny(),
                independent_class_audit_sha256=hashlib.sha256(DEPENDENCY.read_bytes()).hexdigest(),
                receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
                audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report),flush=True)


if __name__=='__main__':
    main()
