import hashlib
import importlib.util
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
DECODER=ROOT/'experiments/pivot_unknown_chart/audit.py'
SIGNATURE=ROOT/'experiments/pivot_head_canonical/audit.py'


def module(path,name):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m


A=module(DECODER,'independent_decoder');B=module(SIGNATURE,'independent_signatures')
TRAIN=[0,1,2,6,7,8];RESERVE=[3,4,5];HEADS=list(itertools.combinations(range(1,13),2))


def required(chart,decoded,n):
    heads=list(itertools.combinations(range(1,n),2));rank=B.signature(chart,n)
    return sorted({c for row in decoded for c in row}|{heads.index((i,i+1)) for i in range(1,n-1) if rank[i]>rank[i+1]})


def check_fit(rows,r,n,u,cap):
    assert r['train_sha256']==A.digest(rows) and r['workers']==16 and r['seed']==654 and r['hint_count']==0
    if r['status'] in ('OPTIMAL','FEASIBLE'):
        chart=r['chart'];assert A.digest(chart)==r['chart_freeze_sha256']
        decoded=A.decode(rows,chart,n,u,cap);assert decoded is not None and decoded==r['train_decoded']
        needed=required(chart,decoded,n);assert needed==r['required_train_palette'] and len(needed)<=cap
    else:
        assert r['status'] in ('UNKNOWN','INFEASIBLE') and 'chart' not in r


def full_decode(rows,r,n,u,cap):
    if 'chart' not in r:
        return None
    out=A.decode(rows,r['chart'],n,u,cap)
    return out if out is not None and len(required(r['chart'],out,n))<=cap else None


def align(decoded,truth):
    forward={};back={}
    for rr,ss in zip(decoded,truth):
        for a,b in zip(rr,ss):
            if a in forward and forward[a]!=b or b in back and back[b]!=a:
                return None
            forward[a]=b;back[b]=a
    return sorted(forward.items())


def main():
    d=json.loads((HERE/'result.json').read_bytes())
    for name,h in d['hashes'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==h
    tiny=json.loads((HERE/'preflight.json').read_bytes());tiny_charts=0
    for c in tiny:
        truth=A.oracle(c['rows'],c['n'],c['u'],c['cap']);assert truth==c['oracle'];tiny_charts+=truth['charts_checked']
        check_fit(c['rows'],c['result'],c['n'],c['u'],c['cap'])
        assert ('chart' in c['result'])==truth['sat']
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];raw=[full[n] for n in A.NAMES]
    src=A.regenerate(654000,13,5,37,list(map(len,raw)))
    saved=json.loads((HERE/'source.json').read_bytes());assert src==saved['source']
    normal=saved['known_normal_form'];known=A.decode(src['rows'],normal['chart'],13,5,37)
    assert known==[[normal['code_map'][c] for c in rr] for rr in src['canonical_inputs']]
    assert B.passes(normal['chart'],normal['palette'],13)
    c=json.loads((HERE/'control.json').read_bytes());r=c['result']
    check_fit([src['rows'][p] for p in TRAIN],r,13,5,37)
    assert r['status']!='INFEASIBLE','known normalized physical witness exists'
    pairs=align(r['train_decoded'],[src['canonical_inputs'][p] for p in TRAIN]) if 'chart' in r else None
    assert (None if pairs is None else [list(x) for x in pairs])==c['alignment_pairs']
    assert A.digest(pairs)==c['alignment_freeze_sha256']
    decoded=full_decode(src['rows'],r,13,5,37);assert decoded==c['full_decoded']
    mapping=dict(pairs) if pairs is not None else None
    aligned=None
    if decoded is not None and mapping is not None and all(x in mapping for p in RESERVE for x in decoded[p]):
        aligned=[[mapping[x] for x in decoded[p]] for p in RESERVE]
    assert aligned==c['aligned_reserve']
    gate=aligned==[src['canonical_inputs'][p] for p in RESERVE]
    assert bool(gate)==c['gate_pass']==d['gate_pass']==d['actual_admitted']
    target=None
    if gate:
        target=json.loads((HERE/'target.json').read_bytes());t=target['result']
        check_fit([raw[p] for p in TRAIN],t,13,5,37)
        assert full_decode(raw,t,13,5,37)==target['full_decoded'] and target['retrospective']
    report=dict(status='PASS',tiny_cases=len(tiny),independent_tiny_charts=tiny_charts,
                source_cells_regenerated=1036,known_normal_form_physically_valid=True,
                first_control_status=r['status'],gate_pass=bool(gate),actual_admitted=bool(gate),
                target_status=target['result']['status'] if target else None,
                label_alignment_training_only=True,large_native_statuses_independently_proved=False,
                independent_decoder_sha256=hashlib.sha256(DECODER.read_bytes()).hexdigest(),
                independent_signature_audit_sha256=hashlib.sha256(SIGNATURE.read_bytes()).hexdigest(),
                receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
                audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(report),flush=True)


if __name__=='__main__':
    main()
