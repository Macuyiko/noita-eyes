import struct
import numpy as np

def verify(path,rows,param,suffix_path):
    p,d,s,k=param;data=path.read_bytes();magic,deck,count=struct.unpack_from('<III',data)
    assert magic==885 and deck==p and count<=20000
    T=sum(len(row)+1 for row in rows);suffix=np.frombuffer(suffix_path.read_bytes(),dtype=np.uint8).reshape(p,T,p)
    offset=np.cumsum([0]+[len(row)+1 for row in rows]).tolist();at=12;seen=set();kinds=[0,0];reasons=[]
    for _ in range(count):
        kind,r,t,target,n=struct.unpack_from('<IIIII',data,at);at+=20
        assert kind in [0,1]and r<len(rows)and t<=len(rows[r])and target<p and 0<n<=p
        labels=list(data[at:at+n]);at+=n;origins=list(data[at:at+n]);at+=n
        assert labels==sorted(set(labels))and len(set(origins))==n and all(x<p for x in origins)
        identity=(bytes(labels),bytes(origins));assert identity not in seen;seen.add(identity)
        assert set(labels)==set(rows[r][:t])|{target}
        loc=dict(zip(labels,origins))
        for step,c in enumerate(rows[r][:t]):
            x=loc[c];h=(x+step*s)%p;assert h<k
            y=(x+d)%p
            for label,q in list(loc.items()):
                if q==x:loc[label]=y
                elif q==y:loc[label]=x
        q=(loc[target]+t*s)%p
        if kind==0:
            assert t<len(rows[r])and rows[r][t]==target and q>=k
        else:assert not suffix[target,offset[r]+t,q]
        kinds[kind]+=1;reasons.append(dict(kind=kind,panel=r,raw=t,target=target,bindings=list(zip(labels,origins))))
    assert at==len(data)
    return dict(count=count,kind_counts=kinds),reasons
