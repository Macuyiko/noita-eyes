"""Illustrative seven-card cipher with an independent orientation dial."""
from itertools import combinations
HEADS=list(combinations(range(1,7),3))
SLOTS=[t for a,b,c in combinations(range(7),3) for t in ((a,b,c),(a,c,b))]
def cyclic(t):return min(t,t[1:]+t[:1],t[2:]+t[:2])
def setup(key,initial,dial):
    if sorted(key)!=list(range(83)):raise ValueError('key must permute83labels')
    h=list(range(7)) if initial is None else list(initial)
    if sorted(h)!=list(range(7)) or dial not in (0,1):raise ValueError('invalid initial state')
    return h,int(dial)
def move(h,pos):
    i,j,k=pos;h[0],h[i],h[j],h[k]=h[i],h[j],h[k],h[0]
def encrypt(commands,key,initial=None,dial=0):
    h,b=setup(key,initial,dial);out=[]
    for command in commands:
        if not 0<=command<33:raise ValueError('command must be0..32')
        if command>=20:
            out.append(key[70+command-20]);b^=int(command==20);continue
        pos=HEADS[command];t=tuple(h[i] for i in pos)
        if b:t=tuple(reversed(t))
        out.append(key[SLOTS.index(cyclic(t))]);move(h,pos)
    return out
def decrypt(ciphertext,key,initial=None,dial=0):
    h,b=setup(key,initial,dial);inverse={c:i for i,c in enumerate(key)};out=[]
    for eye in ciphertext:
        slot=inverse[eye]
        if slot>=70:
            command=20+slot-70;out.append(command);b^=int(command==20);continue
        t=SLOTS[slot]
        if b:t=cyclic(tuple(reversed(t)))
        pos=tuple(sorted(h.index(x) for x in t))
        if pos[0]==0 or cyclic(tuple(h[i] for i in pos))!=t:raise ValueError('unavailable cyclic triple')
        out.append(HEADS.index(pos));move(h,pos)
    return out
