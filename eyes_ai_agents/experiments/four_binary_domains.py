from four_binary_feed import *
import numpy as np
P=Path(__file__)
def system(rows,h):
    edges=[];known=[]
    for panel in ('W1','E2'):
        s=0;lo=25
        for t in range(25,len(rows[panel])):
            i=h[panel,t]
            known.append((s,rows[panel][t],(i+t-lo)%83))
            if i==0:
                edges.append((s,len(edges)+1,t-lo))
                s=len(edges);lo=t+1
    return edges,known
def initial(rows,h):
    ed,fixed=system(rows,h)
    d=np.ones((len(ed)+2,83,83),dtype=np.bool_)
    for s,c,x in fixed:
        assert d[s,c,x]
        d[s,c,:]=False;d[s,:,x]=False;d[s,c,x]=True
    d[-1,list(set(h.values())),0]=False
    return d,ed
def propagate_m(d,edges):
    while True:
        n=d.sum()
        for a in [d,d.transpose(0,2,1)]:
            k=a.sum(axis=2)
            if not k.all():return False
            i,j=np.where(k==1)
            u=a[i,j].argmax(axis=1)
            if len(set(zip(i,u)))!=len(i):return False
            a[i,:,u]=False;a[i,j,u]=True
        p=d[-1]
        for s,t,l in edges:
            # pre-trigger ranks = post-trigger ranks @ permutation
            a=np.roll(d[s],-l,axis=1)
            b=d[t]
            p &= b.T@a
            b &= a@p.T
            d[s] &= np.roll(b@p,l,axis=1)
        if d.sum()==n:return True
if __name__=='__main__':
    d,e=initial(data,heads)
    print(propagate_m(d,e),d.sum(axis=(1,2)))
    for c in [80,82,1,49]:print(c,np.flatnonzero(d[0,c]))
    d[0,82,:]=False;d[0,82,1]=True
    print(propagate_m(d,e),d.sum(axis=(1,2)))
