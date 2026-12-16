from fork_insert_missing import *
import numpy as np,ctypes as ct,tempfile
P=Path(__file__)
keys=['E4','E5','W1','E2','W4','E3','W3','W2','E1']
def scan(order,dim,ties=allties+implied,rows=data,cap=20000,packing=1,sync=0,probe=None):
    lib=ct.CDLL(str(Path(tempfile.gettempdir())/'eyes2120.dll'))
    rr=np.zeros((9,140),np.int32)
    for i,k in enumerate(keys):rr[i,:len(rows[k])]=rows[k]
    n=np.array([len(rows[k]) for k in keys],np.int32)
    edges=np.array([[keys.index(k),i,keys.index(l),j] for (k,i),(l,j) in ties],np.int32)
    ids=np.array([keys.index(k) for k in order],np.int32)
    ans=np.zeros((cap,9),np.int32);counts=np.zeros((10,12),np.int32)
    ptr=lambda x:ct.c_void_p(x.ctypes.data)
    np_probe=np.array(probe if probe is not None else [],np.int32)
    if probe is not None:return lib.probe(ptr(rr),ptr(n),ptr(edges),len(edges),ptr(ids),dim,ptr(np_probe))
    c=lib.scan(ptr(rr),ptr(n),ptr(edges),len(edges),ptr(ids),dim,ptr(ans),cap,ptr(counts),packing,sync)
    print(order[:dim],c,counts[:dim+1,0].tolist(),counts[dim].tolist(),flush=True)
    return ans[:c].tolist(),counts.tolist()
if __name__=='__main__':
    for dim in [2,3,4,5]:scan(keys,dim)
