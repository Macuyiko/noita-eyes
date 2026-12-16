import hashlib
import importlib.util
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
HELPER=ROOT/'experiments/pair_hole_charts/run.py'
spec=importlib.util.spec_from_file_location('pair_subsequence_helper',HELPER)
H=importlib.util.module_from_spec(spec);spec.loader.exec_module(H)
SOURCES=[ROOT/'experiments/pivot_inverse_lag/result.json',ROOT/'experiments/pair_aux_clock/result.json']


def evaluate(rows,h):
    choices=H.auxiliary_sets(H.maps(rows));records=[]
    for aux in choices:
        selected=set(aux);witness=None
        for p,row in enumerate(rows):
            stream=[(i,c) for i,c in enumerate(row) if i>=h and c not in selected]
            for (i,a),(j,b) in zip(stream,stream[1:]):
                if a==b:
                    witness=[p,i,j,a];break
            if witness is not None:
                break
        records.append(dict(auxiliary=aux,witness=witness))
    return dict(payload_raw_offset=h,records=records,
                surviving_auxiliary_sets=sum(r['witness'] is None for r in records))


def main():
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    rows=[full[n] for n in H.NAMES];assert sum(map(len,rows))==1036
    target=[evaluate(rows,h) for h in (0,1,2)]
    print('target',[(r['payload_raw_offset'],len(r['records']),r['surviving_auxiliary_sets']) for r in target],flush=True)
    controls=[]
    for path in SOURCES:
        for c in json.loads(path.read_bytes())['controls']:
            src=c['source'];aux=src.get('auxiliary',sorted(src.get('normalized_wheel',[])))
            results=[evaluate(src['rows'],h) for h in (0,1,2)]
            assert all(next(x for x in r['records'] if x['auxiliary']==aux)['witness'] is None for r in results)
            controls.append(dict(seed=src['seed'],source_sha256=src['source_sha256'],results=results))
            print('source',src['seed'],[(len(r['records']),r['surviving_auxiliary_sets']) for r in results],flush=True)
    files=[ROOT/'data/corpus.json',HELPER,HERE/'PLAN.md',Path(__file__)]+SOURCES
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    (HERE/'result.json').write_text(json.dumps(dict(hashes=hashes,target=target,controls=controls),separators=(',',':'))+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
