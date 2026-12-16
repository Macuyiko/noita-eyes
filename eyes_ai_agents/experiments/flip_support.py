from flip_cuts import *
from collections import defaultdict
import numpy as np
p=Path(__file__)
def supports(rows,e,cuts,events=None):
    n=84+len(cuts) if not events else 85
    seq=segments(e)
    lows=[max([t for a,t in seq if a==k and t<i]+[0]) for k,i in cuts]
    vals={}
    for k,row in rows.items():
        s=1;j=None
        for t,c in enumerate(row):
            for m,(a,b) in enumerate(cuts):
                if a==k and b==t:s=-s;j=m
            if any(k==a and lows[m]<t<b for m,(a,b) in enumerate(cuts)):continue
            v=np.zeros(n,dtype=np.int32);v[c]=s;v[-1]=-t
            if j!=None:v[83+j]=1
            vals[k,t]=v
    if events:
        vals={}
        for k,row in rows.items():
            sign=1;delta=0
            for t,c in enumerate(row):
                v=np.zeros(n,dtype=np.int32);v[c]=sign;v[-1]=delta
                if sign<0:v[83]=1
                vals[k,t]=v
                if (k,t) in events:sign=-sign;delta=-delta
                else:delta-=1
    mat=np.array([vals[x]-vals[y] for x,y in e.values()]+[vals[x] for x in events or []])%83
    pivot=0
    z=np.array(list(vals.values()))%83
    for i in range(n-1):
        ids=np.flatnonzero(mat[pivot:,i])
        if not len(ids):continue
        j=ids[0]+pivot
        mat[[pivot,j]]=mat[[j,pivot]]
        r=mat[pivot]*pow(int(mat[pivot,i]),-1,83)%83
        mat=(mat-mat[:,i,None]*r)%83
        mat[pivot]=r
        nz=np.flatnonzero(z[:,i])
        z[nz]=(z[nz]-z[nz,i,None]*r)%83
        pivot+=1
    assert not mat[pivot:].any()
    groups=defaultdict(int)
    for v in z:groups[v[:-1].tobytes()] |= 1<<int(v[-1])
    return sorted(set(groups.values()),key=lambda x:(-x.bit_count(),x))
def bound(sets,cap,depth=7,budget=1500):
    if sets[0].bit_count()>cap:return True
    mask=(1<<83)-1
    rotations=[[((m<<i)|(m>>(83-i)))&mask for i in range(83)] for m in sets[:depth]]
    nodes=0
    def dfs(j,bits):
        nonlocal nodes
        nodes+=1
        if nodes>=budget or j==len(rotations):return False
        for m in rotations[j]:
            if (bits|m).bit_count()<=cap and not dfs(j+1,bits|m):return False
        return True
    return dfs(1,sets[0])
def main():
    for file,e in [('flip_audit',w),('flip_third',w|{('H3',28):o['H3',28]})]:
        d=json.loads(p.with_name(file+'.json').read_bytes())
        patterns=d['triples'] if 'triples' in d else d['weak'][2]['kept']
        results=[]
        for cuts in patterns:
            sets=supports(data,e,cuts)
            results.append((sets[0].bit_count(),bound(sets,37),bound(sets,60)))
        print(file,len(results),min(results),Counter((a,b) for _,a,b in results),flush=True)
if __name__=='__main__':main()
