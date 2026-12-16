import collections
import gzip
import hashlib
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
WORDS=[(2,40,2,75,31),(6,58,8,59,32),(6,69,7,72,33)]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def rebuild(rows,h):
    histories=[]
    for row in rows:
        # Literal swaps of the84 initial-position tokens, independently locating
        # every emitted tile instead of updating the producer's location array.
        board=[-1]+list(range(83));blank=0;edges=[]
        for eye in row:
            destination=board.index(eye);edges.append((blank,destination))
            board[blank],board[destination]=board[destination],board[blank];blank=destination
        histories.append(edges)
    rowsout=[[1]+[0]*83];coords=[dict(kind='blank_origin')]
    for wi,(a,u,b,v,n)in enumerate(WORDS):
        for j in range(n):
            left=histories[a][u-h+j];right=histories[b][v-h+j];row=[0]*84
            row[left[1]]+=1;row[left[0]]-=1;row[right[1]]-=1;row[right[0]]+=1
            rowsout.append(row);coords.append(dict(window=wi,raw_cells=[[a,u+j],[b,v+j]]))
    return rowsout,coords

def certify(mat,p,drop,data):
    basis=data['basis'];comb=data['combinations'];pivots=data['pivots'];rank=len(pivots)
    assert len(basis)==len(comb)==rank and pivots==sorted(set(pivots))
    sparse=[[(j,x%p)for j,x in enumerate(row)if x%p]for row in mat]
    for k,(row,weights)in enumerate(zip(basis,comb)):
        assert len(row)==84 and len(weights)==len(mat)
        assert all(0<=x<p for x in row+weights)
        assert row[pivots[k]]==1 and all(row[j]==0 for j in range(pivots[k]))
        assert all(row[v]==int(i==k)for i,v in enumerate(pivots))
        if drop>=0:assert weights[drop]==0
        actual=[0]*84
        for r,w in enumerate(weights):
            if w:
                for c,v in sparse[r]:actual[c]+=w*v
        assert [x%p for x in actual]==row
    # Completeness: the pivot values of each original row give its unique
    # coefficients in RREF. Original equations have at most four terms.
    for i,original in enumerate(mat):
        if i==drop:continue
        active=[(original[col]%p,row)for col,row in zip(pivots,basis)if original[col]%p]
        assert all(sum(a*row[j]for a,row in active)%p==original[j]%p for j in range(84))
    signatures=[]
    for token in range(84):
        residual=[int(j==token)for j in range(84)]
        for pivot,row in zip(pivots,basis):
            scale=residual[pivot]
            if scale:residual=[(a-scale*b)%p for a,b in zip(residual,row)]
        signatures.append(tuple(residual))
    groups={}
    for i,signature in enumerate(signatures):groups.setdefault(signature,[]).append(i)
    return sorted(groups.values(),key=lambda x:(-len(x),x)),rank

def source_replay(s,lengths):
    h=s['offset'];initial=s['initial'];assert sorted(initial)==[-1]+list(range(83))
    assert digest(initial)==s['key_hash']and digest(s['inputs'])==s['input_hash']and digest(s['rows'])==s['output_hash']
    assert len(s['offsets'])==37 and len(set(s['offsets']))==37 and not(set(s['offsets'])&{84-v for v in s['offsets']})
    cells=0
    for row,inputs,n in zip(s['rows'],s['inputs'],lengths):
        assert len(row)==len(inputs)==n-h;position={c:i for i,c in enumerate(initial)};blank=0
        for c,d in zip(row,inputs):
            assert d in s['offsets'];target=(blank+d)%84;assert position[c]==target
            assert (position[c]-blank)%84==d
            position[c]=blank;blank=target;position[-1]=blank;cells+=1
        assert all(a!=b for a,b in zip(row,row[1:]))
    for a,u,b,v,n in WORDS:assert s['inputs'][a][u-h:u-h+n]==s['inputs'][b][v-h:v-h+n]
    return cells

def main():
    r=json.loads((HERE/'result.json').read_bytes())
    for path,h in r['hashes'].items():assert sha(ROOT/path)==h
    x=json.loads((ROOT/'data/corpus.json').read_bytes());raw=[x['full'][n]for n in x['names']];assert sum(map(len,raw))==1036
    matrices=json.loads((HERE/'matrices.json').read_bytes());oldpath=ROOT/'experiments/blank_group_offsets/result.json'
    assert sha(oldpath)=='8822fe0f99b7f6c7782f9bef40b9bc19b648a207c9f84c6968969c56275fe8fa'
    old=json.loads(oldpath.read_bytes())
    for h in range(3):
        mat,coords=rebuild([row[h:]for row in raw],h);assert matrices[str(h)]==[mat,coords]
        previous=next(c for c in old['results']if c['payload_raw_offset']==h and c['window_count']==3)
        assert mat==previous['matrix']
    cases=json.loads(gzip.decompress((HERE/'cases.json.gz').read_bytes()));assert len(cases)==582
    expected={(p,h,drop)for p in [2,3]for h in range(3)for drop in [-1]+list(range(1,97))}
    assert {(c['prime'],c['offset'],c['omitted'])for c in cases}==expected
    rows_verified=0
    for j,c in enumerate(cases):
        p,h,drop=c['prime'],c['offset'],c['omitted'];mat,coords=matrices[str(h)]
        assert c['omitted_coordinate']==(None if drop<0 else coords[drop])
        groups,rank=certify(mat,p,drop,c['rref']);rows_verified+=rank
        assert c['classes']==groups and len(groups[0])>84//p and c['result']==dict(status='CAPACITY_UNSAT')
        assert c['rowspace']==digest([p,c['rref']['basis']])
        if j%194==193:print('Verified',j+1,'actual rowspace certificates',flush=True)
    assert r['enumerated_assignments']==r['unique_critical_spaces']==0 and json.loads((HERE/'spaces.json').read_bytes())=={}
    for summary in r['summary']:
        cs=[c for c in cases if c['prime']==summary['prime']and c['offset']==summary['offset']and c['omitted']>0]
        assert summary['counts']=={'CAPACITY_UNSAT':96}and summary['one_error_balanced_omissions']==[]
        sizes=[len(c['classes'][0])for c in cs];assert summary['largest_forced_class_range']==[min(sizes),max(sizes)]
    sources=json.loads((HERE/'sources.json').read_bytes());physical=sum(source_replay(s,list(map(len,raw)))for s in sources)
    proofs=json.loads((HERE/'source_proofs.json').read_bytes());assert len(proofs)==6
    for proof in proofs:
        s=next(s for s in sources if s['offset']==proof['offset']);mat,_=rebuild(s['rows'],s['offset']);assert mat==proof['matrix']
        p=proof['prime'];q=[0]+[s['initial'].index(c)%p for c in range(83)]
        assert q==proof['vector']and q[0]==0 and all(q.count(i)==84//p for i in range(p))
        assert all(sum(a*b for a,b in zip(row,q))%p==0 for row in mat)
        groups,rank=certify(mat,p,-1,proof['rref']);rows_verified+=rank
        assert groups==proof['classes']and len(groups[0])<=84//p
    audit=dict(status='PASS',actual_matrix_cases=len(cases),single_omission_cases=576,
        certified_basis_combinations=rows_verified,source_projection_proofs=len(proofs),physical_source_cells=physical,
        balance_enumeration_used=False,old_matrix_hash=sha(oldpath),result_hash=sha(HERE/'result.json'),checker_hash=sha(Path(__file__)))
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit,indent=2))

if __name__=='__main__':main()
