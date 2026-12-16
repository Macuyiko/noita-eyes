"""Illustrative 33-command cipher; NOT a recovered Eyes construction."""
from itertools import combinations

HEADS=list(combinations(range(1,7),3))
SLOTS=[t for a,b,c in combinations(range(7),3) for t in ((a,b,c),(a,c,b))]

def _parity(head):return sum(head[i]>head[j] for i in range(7) for j in range(i+1,7))%2
def _cyclic(t):return min(t,t[1:]+t[:1],t[2:]+t[:2])
def _setup(key,initial):
    if sorted(key)!=list(range(83)):raise ValueError('key must permute83output labels')
    head=list(range(7)) if initial is None else list(initial)
    if sorted(head)!=list(range(7)):raise ValueError('initial deck must permute7cards')
    return head
def _move(head,positions):
    i,j,k=positions;head[0],head[i],head[j],head[k]=head[i],head[j],head[k],head[0]

def encrypt(commands,key,initial=None,twisted=False):
    head=_setup(key,initial);out=[]
    for command in commands:
        if not 0<=command<33:raise ValueError('command must be0..32')
        if command>=20:out.append(key[70+command-20]);continue
        positions=HEADS[command];triple=tuple(head[i] for i in positions)
        if twisted and _parity(head):triple=tuple(reversed(triple))
        out.append(key[SLOTS.index(_cyclic(triple))]);_move(head,positions)
    return out

def decrypt(ciphertext,key,initial=None,twisted=False):
    head=_setup(key,initial);inverse={eye:s for s,eye in enumerate(key)};out=[]
    for eye in ciphertext:
        if eye not in inverse:raise ValueError('unknown output label')
        slot=inverse[eye]
        if slot>=70:out.append(20+slot-70);continue
        triple=SLOTS[slot]
        if twisted and _parity(head):triple=_cyclic(tuple(reversed(triple)))
        positions=tuple(sorted(head.index(card) for card in triple))
        if positions[0]==0 or _cyclic(tuple(head[i] for i in positions))!=triple:
            raise ValueError('triple is not an available read in this state')
        out.append(HEADS.index(positions));_move(head,positions)
    return out
