import hashlib
import itertools
import json
from pathlib import Path
import random
import time
import kernel as K

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def seed(s):return int.from_bytes(hashlib.sha256(('N98|'+s).encode()).digest()[:8],'big')
def save(p,x):
    with p.open('x',encoding='utf-8') as f:json.dump(x,f,indent=2)
def main():
    started=time.monotonic();OUT.mkdir();small=list(itertools.permutations(range(3)))
    def mul(a,b):return tuple(a[b[i]] for i in range(3))
    def inv(a):return tuple(a.index(i) for i in range(3))
    for a,b in itertools.product(small,repeat=2):assert mul(inv(a),mul(a,b))==b and mul(mul(b,a),inv(a))==b
    for a,g in itertools.product(small,repeat=2):assert K.cycles(g)==K.cycles(mul(inv(a),mul(g,a)))
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    data=json.loads(corpus.read_text());names=['E1','W1','E2','W2','E3','W3','E4','W4','E5'];full=[data['full'][n] for n in names];assert sum(map(len,full))==1036
    plants=[]
    for law in ['R','L','C']:
        for i in range(4):
            rng=random.Random(seed(f'{law}|{i}'));operators=sorted(rng.sample(range(120),26));rows=[];truth=[]
            for template in full:
                row=[template[0]];opword=[]
                for _ in template[1:]:
                    op=rng.choice(operators);opword.append(op);prev=row[-1]
                    nxt=K.MUL[prev][op] if law=='R' else K.MUL[op][prev] if law=='L' else K.MUL[K.MUL[K.INV[op]][prev]][op]
                    row.append(nxt)
                rows.append(row);truth.append(opword)
            result=K.analyze(rows)
            if law!='C':assert result[law]['operator_streams']==truth and result[law]['prefix_support']==operators and result[law]['frozen_suffix_membership']==90
            else:assert result['C_cycle_changes']==[]
            plants.append(dict(law=law,index=i,seed=seed(f'{law}|{i}'),operators=operators,key_sha256=digest(operators),rows=rows,operator_ids=truth,result=result))
    save(OUT/'preflight.json',dict(status='PASS',S3_inverse_pairs=36,S3_conjugates=36,plants=plants))
    fixed={row[0] for row in full}|{66,5};movable=sorted(set(range(83))-fixed);controls=[]
    for i in range(16):
        rng=random.Random(seed(f'control|{i}'));target=list(movable);rng.shuffle(target);mapping=list(range(83))
        for a,b in zip(movable,target):mapping[a]=b
        rows=[[mapping[c] for c in row] for row in full];assert all(mapping[c]==c for c in fixed)
        controls.append(dict(index=i,seed=seed(f'control|{i}'),mapping=mapping,rows=rows,result=K.analyze(rows)))
    assert time.monotonic()-started<120
    report=dict(experiment='N98',actual=K.analyze(full),controls=controls,cosets=K.COSETS,panel_order=names,corpus_sha256=sha(corpus),full_cells=1036,body_cells=1027,
        prefix_body_cells=937,prefix_internal_pairs=928,suffix_cells=90,source_exposed_prediction=True,language_fit=False,solution_claim=False,elapsed=time.monotonic()-started,
        preflight_sha256=sha(OUT/'preflight.json'),hashes={f:sha(HERE/f) for f in ['PROTOCOL.md','kernel.py','run.py']})
    save(OUT/'report.json',report);print('N98actual',[(law,len(report['actual'][law]['internal_prefix_support']),len(report['actual'][law]['full_support'])) for law in ['R','L']],
        'Cchanges',len(report['actual']['C_cycle_changes']),'H2classes',len(report['actual']['H2_full_support']),'seconds',report['elapsed'],flush=True)
if __name__=='__main__':main()
