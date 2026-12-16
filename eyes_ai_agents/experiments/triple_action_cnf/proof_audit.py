"""Regenerate DIMACS independently, then check saved proof by Boolean RUP."""
from concurrent.futures import ProcessPoolExecutor,as_completed
import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path
import time
import rup

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def regenerate(n,maps,last,fixed=None):
    triples=list(itertools.combinations(range(n),3)); count=len(triples); masks=[sum(1<<c for c in t) for t in triples]
    q=lambda x,t:1+x*count+t
    bit=lambda x,c:1+count*count+x*n+c
    gen=lambda j,a,b:1+count*count+count*n+j*n*n+a*n+b
    top=count*count+count*n+(len(maps)-1)*n*n; clauses=[]; counters=[]
    rows=[[q(x,t) for t in range(count)] for x in range(count)]+[[q(x,t) for x in range(count)] for t in range(count)]
    def one(row):
        nonlocal top
        clauses.append(row[:])
        if len(row)==1: return
        previous=None
        for i,x in enumerate(row[:-1]):
            top+=1; current=top; counters.append((current,row[:i+1]))
            clauses.append([-x,current])
            if previous is not None: clauses.extend([[-previous,current],[-x,-previous]])
            previous=current
        clauses.append([-row[-1],-previous])
    for row in rows: one(row)
    clauses.append([q(0,0)])
    for x in range(count):
        for t,triple in enumerate(triples):
            for c in range(n): clauses.append([-q(x,t),bit(x,c) if c in triple else -bit(x,c)])
    for j,mapping in enumerate(maps[:-1]):
        for a in range(n): one([gen(j,a,b) for b in range(n)])
        for b in range(n): one([gen(j,a,b) for a in range(n)])
        for x,y in mapping.items():
            for a in range(n):
                for b in range(n): clauses.extend([[-gen(j,a,b),-bit(x,a),bit(y,b)],[-gen(j,a,b),bit(x,a),-bit(y,b)]])
    for x,y in maps[-1].items():
        for t,triple in enumerate(triples):
            image=tuple(sorted(last[c] for c in triple)); clauses.append([-q(x,t),q(y,triples.index(image))])
    if fixed is not None:
        for x,mask in enumerate(fixed): clauses.append([q(x,masks.index(mask))])
    return top,clauses,counters


def parse(content):
    lines=content.decode().splitlines(); header=lines[0].split(); assert header[:2]==['p','cnf']
    clauses=[]
    for line in lines[1:]:
        values=list(map(int,line.split())); assert values[-1]==0 and all(values[:-1]); clauses.append(values[:-1])
    assert int(header[3])==len(clauses); return int(header[2]),clauses


def check_case(task):
    name,maps,result=task; started=time.monotonic(); index=result['index']; prefix=f'{name}_{index:03}'
    content=gzip.open(HERE/f'{prefix}.cnf.gz','rb').read()
    assert hashlib.sha256(content).hexdigest()==result['cnf_sha256']
    top,clauses=parse(content); expected_top,expected,_=regenerate(9,maps,result['last'])
    assert top==expected_top==result['variables'] and clauses==expected and len(clauses)==result['clauses']
    path=HERE/f'{prefix}.drup.gz'; assert sha(path)==result['proof_sha256']
    proof=gzip.open(path,'rt',encoding='ascii').read().splitlines(); assert len(proof)==result['proof_lines']
    verdict=rup.verify(top,clauses,proof,max_lines=500000,seconds=300)
    out={'name':name,'index':index,'cnf_sha256':result['cnf_sha256'],'proof_sha256':result['proof_sha256'],
         'verification':verdict,'total_seconds':time.monotonic()-started}
    (HERE/f'{prefix}.checked.json').write_text(json.dumps(out,indent=2)+'\n')
    return out


def main():
    receipt=json.loads((HERE/'result.json').read_text()); actual=receipt['phases'][0]
    assert actual['name']=='actual' and actual['status']=='ALL_CASES_UNSAT' and len(actual['terminal'])==9
    maps=[{int(k):v for k,v in m.items()} for m in actual['maps']]
    results=[]
    with ProcessPoolExecutor(max_workers=4) as pool:
        tasks=[('actual',maps,actual['terminal'][str(i)]) for i in range(9)]
        for future in as_completed([pool.submit(check_case,t) for t in tasks]):
            out=future.result(); results.append(out); print('proof',out['index'],out['verification'],flush=True)
    passed=all(r['verification']['status']=='CHECKED_RUP_UNSAT' for r in results)
    out={'status':'ALL_NINE_CHECKED' if passed else 'INCOMPLETE_CERTIFICATION','cases':sorted(results,key=lambda r:r['index']),
         'result_sha256_at_check':sha(HERE/'result.json'),'checker_sha256':sha(Path(__file__)),'rup_sha256':sha(HERE/'rup.py')}
    (HERE/'proof_audit.json').write_text(json.dumps(out,indent=2)+'\n'); print(out['status'],flush=True)


if __name__=='__main__': main()
