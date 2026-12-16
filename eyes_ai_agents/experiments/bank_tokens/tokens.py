"""Static ownership and colored reuse distances; no cipher/key fitting."""


def selected_tokens(row,H,n):
    owner={c:c for c in range(n) if c!=H};top=H;out=[]
    for c in row:
        if c==top:out.append(None);continue
        token=owner.pop(c);owner[top]=token;top=c;out.append(token)
    return out


def masks(events):
    last={};out=[]
    for t,b in enumerate(events):
        if b is None:out.append({'token':None});continue
        first=b not in last;before=last.get(b,-1)
        mask=sum(1<<v for v,when in last.items() if first or when>before)
        out.append({'token':b,'first':first,'mask':mask,'distinct':mask.bit_count()})
        last[b]=t
    return out


def slots(deck,k,row):
    n=len(deck);H=deck[k];events=selected_tokens(row,H,n);patterns=masks(events)
    banks=[list(deck[:k][::-1]),list(deck[k+1:])]
    side={b:j for j,bank in enumerate(banks) for b in bank}
    distance={b:i+1 for bank in banks for i,b in enumerate(bank)}
    left=sum(1<<b for b in banks[0]);out=[]
    for event,p in zip(events,patterns):
        if event is None:out.append(k);continue
        j=side[event];bank=banks[j];physical=bank.index(event)+1
        if p['first']:
            behind=sum(1<<b for b in side if side[b]==j and distance[b]>distance[event])
            formula=distance[event]+(p['mask']&behind).bit_count()
        else:
            count=(p['mask']&left).bit_count()
            formula=1+(count if j==0 else p['distinct']-count)
        assert formula==physical
        out.append(k-formula if j==0 else k+formula)
        bank.remove(event);bank.insert(0,event)
    return out,events,patterns
