"""Finite planned scope map of exact necessary parity certificates."""
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import random
import time

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
spec=importlib.util.spec_from_file_location('n90_frozen_relations',ROOT/'experiments/bank_relations/relations.py');R=importlib.util.module_from_spec(spec);spec.loader.exec_module(R)
LINKS=[[2,39,2,74,32],[6,57,8,58,33],[6,68,7,71,34]]
MINI=[[0,2,1,3,2],[1,5,2,4,2],[0,6,2,7,2]]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,x):
    with p.open('x',encoding='utf-8') as f:json.dump(x,f,indent=2)
def subset(links,mask):return [a for i,a in enumerate(links) if mask>>i&1]

def certify(problem):
    if problem['structural']:return dict(status='STRUCTURAL',witness=problem['structural'][0])
    basis={}
    for i,e in enumerate(problem['equations']):
        row=sum((x%2)<<j for j,x in enumerate(e['coefficients']));rhs=e['rhs']%2;used=1<<i
        for j,(old,b,w) in sorted(basis.items()):
            if row>>j&1:row^=old;rhs^=b;used^=w
        if not row:
            if rhs:return dict(status='PARITY_CONTRADICTION',indices=[j for j in range(len(problem['equations'])) if used>>j&1])
        else:basis[(row&-row).bit_length()-1]=(row,rhs,used)
    return dict(status='PARITY_NOT_CONTRADICTED',parity_rank=len(basis))

def physical(deck,k,rows):
    out=[]
    for row in rows:
        d=list(deck);q=[]
        for c in row:p=d.index(c);q.append(p);d.pop(p);d.insert(k,c)
        out.append(q)
    return out

def calibrate():
    rng=random.Random(9001);cases=[]
    for body,allow in itertools.product([False,True],repeat=2):
        for trial in range(8):
            n=5;deck=list(range(n));rng.shuffle(deck);k=rng.randrange(n);H=deck[k]
            parent=list(range(30))
            def find(x):
                while parent[x]!=x:x=parent[x]
                return x
            for a,s,b,t,length in MINI:
                for j in range(length):parent[find(a*10+s+j)]=find(b*10+t+j)
            choices=[p for p in range(n) if allow or p!=k];values={find(i):rng.choice(choices) for i in range(30)}
            ops=[[values[find(i*10+j)] for j in range(10)] for i in range(3)];mechanical=[]
            for q in ops:
                d=list(deck);row=[]
                for p in q:c=d.pop(p);row.append(c);d.insert(k,c)
                mechanical.append(row)
            full=[[rng.randrange(n)]+row for row in mechanical] if body else mechanical
            shift=int(body);full_links=[[a,s+shift,b,t+shift,length] for a,s,b,t,length in MINI]
            rows=[row[shift:] for row in full];links=[[a,s-shift,b,t-shift,length] for a,s,b,t,length in full_links]
            assert rows==mechanical and physical(deck,k,rows)==ops
            for mask in range(1,8):
                selected=subset(links,mask);p=R.compile_relations(rows,n,H,selected,allow);cert=certify(p)
                assert cert['status']=='PARITY_NOT_CONTRADICTED' and all(ops[a][s:s+l]==ops[b][t:t+l] for a,s,b,t,l in selected)
                x=[]
                for g in p['components']:
                    colors={int(b in deck[:k]) for b in g};assert len(colors)==1;x.append(colors.pop())
                assert all(sum(c*v for c,v in zip(e['coefficients'],x))==e['rhs'] for e in p['equations'])
            empty=R.compile_relations(rows,n,H,[],allow);assert len(empty['components'])==n-1 and empty['equations']==[]
            key=dict(deck=deck,depth=k)
            cases.append(dict(body=body,allow_center=allow,trial=trial,full_rows=full,full_links=full_links,rows=rows,links=links,slots=ops,key=key,
                key_sha256=hashlib.sha256(json.dumps(key,sort_keys=True,separators=(',',':')).encode()).hexdigest()))
    return cases

def main():
    start=time.monotonic();OUT.mkdir();cal=calibrate();save(OUT/'calibration.json',dict(seed=9001,status='PASS',cases=cal))
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    full=json.loads(corpus.read_text())['full'];names=['E1','W1','E2','W2','E3','W3','E4','W4','E5'];assert sum(map(len,full.values()))==1036
    save(OUT/'input.json',dict(corpus_sha256=sha(corpus),panel_order=names,full_links=LINKS,full_lengths=[len(full[n]) for n in names],actual_conditions=2324,first_policy=['full','body'],center_policy=['forbidden','allowed'],subsets=list(range(1,8))))
    records=[]
    for body,allow in itertools.product([False,True],repeat=2):
        shift=int(body);rows=[full[n][shift:-10] for n in names];links=[[a,s-shift,b,t-shift,l] for a,s,b,t,l in LINKS]
        assert sum(map(len,rows))==(937 if body else 946)
        for mask in range(1,8):
            centers=[]
            for H in range(83):
                assert time.monotonic()-start<120
                p=R.compile_relations(rows,83,H,subset(links,mask),allow);centers.append(dict(H=H,components=len(p['components']),equations=len(p['equations']),certificate=certify(p)))
            counts={s:sum(c['certificate']['status']==s for c in centers) for s in ['STRUCTURAL','PARITY_CONTRADICTION','PARITY_NOT_CONTRADICTED']}
            records.append(dict(body=body,allow_center=allow,mask=mask,centers=centers,status_counts=counts,all_centers_obstructed=(counts['PARITY_NOT_CONTRADICTED']==0)))
    report=dict(experiment='N90',conditions=sum(len(r['centers']) for r in records),records=records,elapsed=time.monotonic()-start,actual_key_fits=0,suffix_scores=0,solution_claim=False,
        hashes={f:sha(HERE/f) for f in ['PROTOCOL.md','run.py']},relation_kernel_sha256=sha(ROOT/'experiments/bank_relations/relations.py'),calibration_sha256=sha(OUT/'calibration.json'),input_sha256=sha(OUT/'input.json'))
    save(OUT/'report.json',report)
    for r in records:print('body',r['body'],'allow',r['allow_center'],'mask',r['mask'],r['status_counts'],flush=True)
    print('N90complete',report['conditions'],'conditions',report['elapsed'],'seconds',flush=True)

if __name__=='__main__':main()
