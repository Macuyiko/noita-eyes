import collections
import ctypes as C
import gzip
import hashlib
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
WORDS=[(2,40,2,75,31),(6,58,8,59,32),(6,69,7,72,33)]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n')

def matrix(rows,offset):
    paths=[]
    for row in rows:
        blank=0;where=list(range(1,84));edges=[]
        for c in row:
            target=where[c];edges.append((blank,target));where[c]=blank;blank=target
        paths.append(edges)
    result=[[1]+[0]*83];coords=[dict(kind='blank_origin')]
    for window,(a,u,b,v,n)in enumerate(WORDS):
        for j in range(n):
            x,y=paths[a][u-offset+j];z,w=paths[b][v-offset+j];row=[0]*84
            for k,s in [(y,1),(x,-1),(w,-1),(z,1)]:row[k]+=s
            result.append(row);coords.append(dict(window=window,raw_cells=[[a,u+j],[b,v+j]]))
    assert len(result)==97
    return result,coords

def native(rows,p,drop):
    n=len(rows);lib=C.CDLL(str(HERE/'rref.dll'));lib.reduce.argtypes=[C.c_int]*3+[C.POINTER(C.c_int),C.POINTER(C.c_uint8),C.POINTER(C.c_uint8),C.POINTER(C.c_int)]
    data=(C.c_int*(n*84))(*[v for row in rows for v in row]);basis=(C.c_uint8*(84*84))();coeff=(C.c_uint8*(84*n))();pivots=(C.c_int*84)()
    rank=lib.reduce(p,n,drop,data,basis,coeff,pivots);assert 0<=rank<=84
    return dict(pivots=list(pivots)[:rank],basis=[list(basis[i*84:(i+1)*84])for i in range(rank)],
        combinations=[list(coeff[i*n:(i+1)*n])for i in range(rank)])

def classes(data,p):
    bypivot={col:i for i,col in enumerate(data['pivots'])};free=[c for c in range(84)if c not in bypivot];signatures=[]
    for c in range(84):
        signatures.append(tuple((int(c==f)if c not in bypivot else-data['basis'][bypivot[c]][f])%p for f in free))
    groups={}
    for c,v in enumerate(signatures):groups.setdefault(v,[]).append(c)
    return sorted(groups.values(),key=lambda g:(-len(g),g)),[list(v)for v in zip(*signatures)]

def balance(basis,p,limit):
    d=len(basis);total=p**d;visited=0
    if p==2:
        vectors=[sum(v<<i for i,v in enumerate(b))for b in basis];value=0
        for q in range(min(total,limit)):
            if q:value^=vectors[(q&-q).bit_length()-1]
            visited+=1
            if value.bit_count()==42:return dict(status='BALANCED',visited=visited,total=total,vector=[value>>i&1 for i in range(84)])
    else:
        allbits=(1<<84)-1;vectors=[(sum((v==1)<<i for i,v in enumerate(b)),sum((v==2)<<i for i,v in enumerate(b)))for b in basis]
        digits=[0]*d;direction=[1]*d;one=two=0
        for q in range(min(total,limit)):
            visited+=1
            if one.bit_count()==28 and two.bit_count()==28:return dict(status='BALANCED',visited=visited,total=total,vector=[1 if one>>i&1 else 2 if two>>i&1 else 0 for i in range(84)])
            if q+1==min(total,limit):break
            i=0
            while i<d and not 0<=digits[i]+direction[i]<3:direction[i]*=-1;i+=1
            if i==d:break
            digits[i]+=direction[i];b1,b2=vectors[i]
            if direction[i]<0:b1,b2=b2,b1
            zero=allbits^(one|two);bz=allbits^(b1|b2)
            one,two=(zero&b1)|(one&bz)|(two&b2),(zero&b2)|(two&bz)|(one&b1)
    return dict(status='NO_BALANCE'if visited==total else'UNKNOWN_ENUM_CAP',visited=visited,total=total)

def source(offset,lengths):
    seed=842000+offset;rng=random.Random(seed);initial=[-1]+rng.sample(range(83),83)
    representatives=rng.sample(range(1,42),37);offsets=[s if rng.randrange(2) else 84-s for s in representatives]
    positions=[(a,j)for a,n in enumerate(lengths)for j in range(n-offset)];parent={x:x for x in positions}
    def root(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    for a,u,b,v,n in WORDS:
        for t in range(n):
            x,y=root((a,u-offset+t)),root((b,v-offset+t));parent[max(x,y)]=min(x,y)
    codes={r:rng.choice(offsets)for r in sorted({root(x)for x in positions})};inputs=[];rows=[]
    for a,n in enumerate(lengths):
        board=initial[:];blank=0;word=[];ct=[]
        for j in range(n-offset):
            step=codes[root((a,j))];target=(blank+step)%84;ct.append(board[target]);word.append(step)
            board[blank],board[target]=board[target],board[blank];blank=target
        inputs.append(word);rows.append(ct)
    assert all(x!=y for row in rows for x,y in zip(row,row[1:]))
    return dict(seed=seed,offset=offset,initial=initial,inputs=inputs,rows=rows,offsets=offsets,key_hash=digest(initial),input_hash=digest(inputs),output_hash=digest(rows))

def main():
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    c=json.loads(corpus.read_bytes());raw=[c['full'][n]for n in c['names']];assert sum(map(len,raw))==1036
    src=[source(h,list(map(len,raw)))for h in range(3)];save('sources.json',src);source_proofs=[]
    for s in src:
        mat,_=matrix(s['rows'],s['offset']);q=[0]+[s['initial'].index(c)for c in range(83)]
        for p in [2,3]:
            vector=[v%p for v in q];assert all(vector.count(k)==84//p for k in range(p))and all(sum(a*b for a,b in zip(row,vector))%p==0 for row in mat)
            data=native(mat,p,-1);groups,_=classes(data,p);assert len(groups[0])<=84//p
            source_proofs.append(dict(offset=s['offset'],prime=p,matrix=mat,rref=data,vector=vector,classes=groups))
    save('source_proofs.json',source_proofs)
    matrices={h:matrix([r[h:]for r in raw],h)for h in range(3)};save('matrices.json',matrices)
    cases=[];spaces={};remaining=10000000
    for p in [2,3]:
        for h in range(3):
            mat,coords=matrices[h];groupcounts=collections.Counter()
            for drop in [-1]+list(range(1,97)):
                data=native(mat,p,drop);groups,basis=classes(data,p);largest=len(groups[0]);space=digest([p,data['basis']])
                if largest>84//p:result=dict(status='CAPACITY_UNSAT')
                else:
                    if space not in spaces:
                        result=balance(basis,p,min(2000000,remaining));remaining-=result['visited'];spaces[space]=dict(prime=p,basis=basis,result=result)
                    result=spaces[space]['result']
                if result['status']=='BALANCED':
                    q=result['vector'];assert q[0]==0 and all(q.count(k)==84//p for k in range(p))
                    bad=[i for i,row in enumerate(mat)if sum(a*b for a,b in zip(row,q))%p]
                    assert bad==[drop]
                groupcounts[result['status']]+=1
                cases.append(dict(prime=p,offset=h,omitted=drop,omitted_coordinate=None if drop<0 else coords[drop],
                    rref=data,classes=groups,rowspace=space,result=result))
            print('COMPLETE',p,h,dict(groupcounts),flush=True)
    (HERE/'cases.json.gz').write_bytes(gzip.compress(json.dumps(cases,separators=(',',':')).encode(),mtime=0));save('spaces.json',spaces)
    summary=[]
    for p in [2,3]:
        for h in range(3):
            cs=[x for x in cases if x['prime']==p and x['offset']==h and x['omitted']>0]
            summary.append(dict(prime=p,offset=h,counts=dict(collections.Counter(c['result']['status']for c in cs)),
                largest_forced_class_range=[min(len(c['classes'][0])for c in cs),max(len(c['classes'][0])for c in cs)],
                one_error_balanced_omissions=[c['omitted']for c in cs if c['result']['status']=='BALANCED']))
    save('result.json',dict(summary=summary,cases=len(cases),enumerated_assignments=10000000-remaining,unique_critical_spaces=len(spaces),
        hashes={str(p.relative_to(ROOT)):sha(p)for p in [corpus,HERE/'PLAN.md',HERE/'run.py',HERE/'rref.c',HERE/'rref.dll',HERE/'sources.json',HERE/'source_proofs.json',HERE/'matrices.json',HERE/'cases.json.gz',HERE/'spaces.json']}))
    print('CASES',len(cases),'ENUMERATED',10000000-remaining,'SPACES',len(spaces),flush=True)

if __name__=='__main__':main()
