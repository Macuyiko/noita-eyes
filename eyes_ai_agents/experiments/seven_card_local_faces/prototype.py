"""Illustrative 33-command cipher with35local face memories; not an Eyes key."""
from itertools import combinations
TRIPLES=list(combinations(range(7),3));HEADS=list(combinations(range(1,7),3))
def setup(key,initial,faces):
    if sorted(key)!=list(range(83)):raise ValueError('key must permute83outputs')
    h=list(range(7)) if initial is None else list(initial)
    bits=[0]*35 if faces is None else list(faces)
    if sorted(h)!=list(range(7)) or len(bits)!=35 or any(b not in (0,1) for b in bits):raise ValueError('invalid state')
    return h,bits
def step(head,bits,command,key):
    if not 0<=command<33:raise ValueError('command must be0..32')
    h=head[:];f=bits[:]
    if command>=20:
        if command==20:f=[b^1 for b in f]
        return key[70+command-20],h,f
    i,j,k=HEADS[command];T=TRIPLES.index(tuple(sorted((h[i],h[j],h[k]))))
    eye=key[2*T+f[T]]
    if i%2:f[T]^=1
    h[0],h[i],h[j],h[k]=h[i],h[j],h[k],h[0]
    return eye,h,f
def rewind(head,bits,command):
    h=head[:];f=bits[:]
    if command>=20:
        if command==20:f=[b^1 for b in f]
        return h,f
    i,j,k=HEADS[command];h[0],h[i],h[j],h[k]=h[k],h[0],h[i],h[j]
    T=TRIPLES.index(tuple(sorted((h[i],h[j],h[k]))))
    if i%2:f[T]^=1
    return h,f
def encrypt(commands,key,initial=None,faces=None):
    h,f=setup(key,initial,faces);out=[]
    for c in commands:eye,h,f=step(h,f,c,key);out.append(eye)
    return out
def decrypt(ciphertext,key,initial=None,faces=None):
    h,f=setup(key,initial,faces);inverse={eye:i for i,eye in enumerate(key)};out=[]
    for eye in ciphertext:
        slot=inverse[eye]
        if slot>=70:command=20+slot-70
        else:
            T,b=divmod(slot,2);pos=tuple(sorted(h.index(v) for v in TRIPLES[T]))
            if pos[0]==0 or f[T]!=b:raise ValueError('unavailable local face output')
            command=HEADS.index(pos)
        expected,h,f=step(h,f,command,key);assert expected==eye;out.append(command)
    return out
