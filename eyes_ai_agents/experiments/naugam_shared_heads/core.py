import hashlib,json,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
class Bits:
    def __init__(self,n,d,s):self.n=n;self.d=d;self.s=s;self.all=(1<<n)-1
    def rot(self,x,r):
        r%=self.n;return((x<<r)|(x>>(self.n-r)))&self.all if r else x&self.all
    def blocked(self,H):
        count=H.bit_count()
        if count==1:return H|self.rot(H,self.d)
        if count==2 and self.d:return H&self.rot(H,self.d)
        return 0
    def forward(self,F,H,emit):
        if not H:return 0
        if emit:return self.rot(F&H,self.d+self.s)
        ans=self.rot(F&~self.blocked(H),self.s)
        if self.d:ans|=self.rot(F&self.rot(H,self.d),self.s-self.d)
        return ans
    def backward(self,B,H,emit):
        if not H:return 0
        if emit:return self.rot(B,-self.d-self.s)&H
        ans=self.rot(B,-self.s)&~self.blocked(H)
        if self.d:ans|=self.rot(B,self.d-self.s)&self.rot(H,self.d)
        return ans
    def support(self,F,B,H,emit):
        if not H:return 0
        if emit:return H&F&self.rot(B,-self.d-self.s)
        A=F&self.rot(B,-self.s);count=A.bit_count()
        if count>=3 or(count==2 and not self.d):ans=H
        elif count==2:ans=H&~(A&self.rot(A,-self.d))
        elif count==1:ans=H&~(A|self.rot(A,-self.d))
        else:ans=0
        if self.d:ans|=H&self.rot(F,-self.d)&self.rot(B,-self.s)
        return ans
def regular(row,card,param,heads,root):
    n,d,s,k=param;b=Bits(n,d,s);F=[root]
    for c,H in zip(row,heads):F.append(b.forward(F[-1],H,c==card))
    B=[0]*(len(row)+1);B[-1]=b.all
    for t in range(len(row)-1,-1,-1):B[t]=b.backward(B[t+1],heads[t],row[t]==card)
    supports=[b.support(F[t],B[t+1],H,row[t]==card)for t,H in enumerate(heads)]
    return supports,root&B[0],bool(F[-1]),F,B
def worker(request):
    param,jobs=request;answer=[]
    for i,card,row,heads,root in jobs:
        supported,R,alive,_,_=regular(row,card,param,heads,root);answer.append((i,card,supported,R,alive))
    return answer
def matching(roots):
    owner={}
    def augment(c,seen,right,left):
        left.add(c);pool=roots[c]
        while pool:
            bit=pool&-pool;pool^=bit;q=bit.bit_length()-1
            if q in seen:continue
            seen.add(q);right.add(q)
            if q not in owner or augment(owner[q],seen,right,left):owner[q]=c;return True
        return False
    for c in sorted(range(len(roots)),key=lambda c:(roots[c].bit_count(),c)):
        right=set();left=set()
        if not augment(c,set(),right,left):
            union=0
            for a in left:union|=roots[a]
            assert union.bit_count()<len(left)
            return dict(status='HALL_FAILURE',cards=sorted(left),slots=[q for q in range(len(roots))if union>>q&1])
    result=[None]*len(roots)
    for q,c in owner.items():result[c]=q
    return dict(status='MATCHING',positions=result)
def initial(rows,param):
    n,d,s,k=param;return [[(1<<(n if t==0 else k))-1 for t in range(len(row))]for row in rows],[(1<<n)-1]*n
def propagate(rows,param,pool=None,truth=None,cap=64,seconds=600):
    start=time.perf_counter();H,R=initial(rows,param);history=[];n=param[0];status='UNKNOWN'
    for sweep in range(cap):
        beforeH=[row[:]for row in H];beforeR=R[:];jobs=[[]for _ in range(16 if pool else 1)]
        for i,row in enumerate(rows):
            for card in range(n):jobs[(i*n+card)%len(jobs)].append((i,card,row,beforeH[i],beforeR[card]))
        requests=[(param,v)for v in jobs];batches=list(pool.map(worker,requests))if pool else[worker(req)for req in requests]
        supports=sorted((v for batch in batches for v in batch),key=lambda v:(v[0],v[1]));removals=[];empty_constraints=[]
        for i,card,S,Q,alive in supports:
            if not alive:empty_constraints.append([i,card])
            for t,mask in enumerate(S):
                removed=H[i][t]&~mask
                if removed:removals.append(['head',i,t,card,removed]);H[i][t]&=mask
            removed=R[card]&~Q
            if removed:removals.append(['root',card,i,removed]);R[card]&=Q
        match=matching(R);empty_heads=[[i,t]for i,row in enumerate(H)for t,v in enumerate(row)if not v];empty_roots=[c for c,v in enumerate(R)if not v]
        if truth:
            key,words=truth;assert all(R[c]>>key.index(c)&1 for c in range(n))
            assert all(H[i][t]>>h&1 for i,word in enumerate(words)for t,h in enumerate(word))
        item=dict(sweep=sweep,before_heads=beforeH,before_roots=beforeR,removals=removals,after_heads=[row[:]for row in H],after_roots=R[:],matching=match,
                  empty_constraints=empty_constraints,empty_heads=empty_heads,empty_roots=empty_roots,elapsed=time.perf_counter()-start)
        history.append(item)
        if pool:print('SWEEP',sweep,'removed',sum(v[-1].bit_count()for v in removals),'headbits',sum(v.bit_count()for row in H for v in row),'rootbits',sum(v.bit_count()for v in R),'seconds',round(item['elapsed'],2),flush=True)
        if empty_constraints or empty_heads or empty_roots or match['status']=='HALL_FAILURE':status='IMPOSSIBLE_RELAXATION';break
        if H==beforeH and R==beforeR:status='OPEN_RELAXATION';break
        if time.perf_counter()-start>=seconds:break
    return dict(status=status,parameter=param,history=history,heads=H,roots=R,seconds=time.perf_counter()-start,
                source_truth_retained=bool(truth),raw_key_recovered=False)
