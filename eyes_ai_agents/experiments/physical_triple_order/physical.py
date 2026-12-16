"""Literal physical replay, separate from the Boolean encoder."""
import itertools


def allowed(n):
    forbidden={tuple(range(k))+tuple(range(3,6-k)) for k in range(4) if 3-k<=n-3}
    return [p for p in itertools.combinations(range(n),3) if p not in forbidden]


def replay(chart,rows,head0,windows,n=9,require_legal=True):
    masks=[sum(1<<c for c in t) for t in itertools.combinations(range(n),3)]
    initial={7:-1,**{mask:tile for tile,mask in enumerate(chart[1:])}};valid=set(allowed(n));words={};heads={}
    for name,row in rows.items():
        board=initial.copy();head=list(head0);blank=7;word=[];history=[head[:]]
        for t,c in enumerate(row):
            address=next(mask for mask,tile in board.items() if tile==c)
            p=tuple(i for i,card in enumerate(head) if address>>card&1)
            if p==(0,1,2) or (require_legal and p not in valid):return None,{'kind':'ILLEGAL_INPUT','panel':name,'position':t,'input':list(p)}
            selected=[head[i] for i in p];head=selected+[card for i,card in enumerate(head) if i not in p]
            board[blank]=c;board[address]=-1;blank=address;word.append(p);history.append(head[:])
        # Reverse all states and then forward encrypt without using CT lookup.
        end=board.copy();last=head[:]
        for p,c in zip(reversed(word),reversed(row)):
            slots=list(p)+[i for i in range(n) if i not in p];previous=[None]*n
            for i,slot in enumerate(slots):previous[slot]=head[i]
            address=sum(1<<card for card in previous[:3]);assert board[blank]==-1 and board[address]==c
            board[blank]=c;board[address]=-1;blank=address;head=previous
        assert board==initial and head==list(head0) and blank==7
        board=initial.copy();head=list(head0);blank=7;cipher=[]
        for p in word:
            head=[head[i] for i in list(p)+[i for i in range(n) if i not in p]]
            address=sum(1<<card for card in head[:3]);cipher.append(board[address]);board[blank]=board[address];board[address]=-1;blank=address
        assert cipher==row and board==end and head==last;words[name]=word;heads[name]=history
    for j,(a,s,e,b,t) in enumerate(windows):
        if words[a][s:e]!=words[b][t:t+e-s]:return None,{'kind':'WORD_MISMATCH','word':j}
    return {'words':words,'heads':heads},None


def normalize(chart,head,n=9):
    rename={card:head.index(card) for card in range(n)}
    transformed=[sum(1<<rename[c] for c in range(n) if mask>>c&1) for mask in chart]
    masks=[sum(1<<c for c in t) for t in itertools.combinations(range(n),3)]
    board=[-1]*len(masks)
    for tile,mask in enumerate(transformed[1:]):board[masks.index(mask)]=tile
    return transformed,{'initial_board':board,'initial_head':list(range(n))}
