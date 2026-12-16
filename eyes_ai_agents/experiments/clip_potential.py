from fresh_inputs import *
import numpy as np
from clip_linear import data,es
def reduce(rows,edges):
 c=sorted({(k,i-d) for e in edges for k,i in e[:2] for d in (0,1)})
 M=np.zeros((len(edges),83+len(c)),dtype=int)
 for z,e in enumerate(edges):
    for (a,i),sign in zip(e[:2],(1,-1)):
        for y,w in [(i,sign),(i-1,-sign)]:
            M[z,rows[a][y]]+=w
            M[z,83+c.index((a,y))]-=w
 m=M%83;k=0;free=np.eye(m.shape[1],dtype=int)
 for i in range(83):
    if not any(m[k:,i]):continue
    t=k+np.argmax(m[k:,i]);m[[k,t]]=m[[t,k]];m[k]=m[k]*pow(int(m[k,i]),-1,83)%83
    n=m[:,i].copy();n[k]=0;m=(m-n[:,None]*m[k])%83
    free=(free-free[:,i,None]*m[k])%83;k+=1
 groups=defaultdict(list)
 for i,row in enumerate(free[:83]):groups[tuple(row[:83])].append(i)
 return c,m[k:,83:],free[:83,83:],list(groups.values())
if __name__=='__main__':
 c,m,f,g=reduce(data,es)
 print(len(c),len([x for x in m if any(x)]),[x for x in g if len(x)>1])
 for x in g:
    if len(x)>1:print(x[0],[(i,abs((f[i]-f[x[0]]+41)%83-41).sum().item()) for i in x])
