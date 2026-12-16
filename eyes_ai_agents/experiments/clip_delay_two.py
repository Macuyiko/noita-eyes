"""For any turns allow free additive phases and ignore two reads per segment."""
from clip_delay import *
def check(t):
 eq,ne,_=constraints(t,{i for g in blocks(t) for i in g[:2]})
 j=np.arange(66)
 coeff=np.stack([np.ones(66,dtype=np.int16),j>=J,j>t],axis=1)
 equal=eq@coeff
 distinct=ne@coeff
 if (~distinct.any(axis=1)).any():return 'path'
 assert any(np.array_equal(abs(v),[0,0,1]) for v in equal)
 assert (~distinct[:,:2].any(axis=1)).any()
 return 'cycle'
if __name__=="__main__":
 print([t for t in range(66) if check(t)=='cycle'])

