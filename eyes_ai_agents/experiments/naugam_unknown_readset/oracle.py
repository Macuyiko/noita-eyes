from core_oracle import encrypt,parse_model,scan_cnf,bits_value
import core_oracle


def independent(heads,p):
    used=set(heads)
    return not any((h+1)%p in used for h in used)


def literal_decode(rows,key,param):
    # Independent physical replay: check used heads as they arise, no SAT masks.
    p,d,s=param;words=[];used=set()
    if key[0]!=rows[0][0]:return None
    for row in rows:
        deck=list(key);word=[]
        for code in row:
            h=deck.index(code)
            if (h-1)%p in used or (h+1)%p in used:return None
            used.add(h);word.append(h)
            j=(h+d)%p;deck[h],deck[j]=deck[j],deck[h]
            deck=deck[-s:]+deck[:-s]if s else deck
        words.append(word)
    return words


def physical_model(schema,truth):
    physical=core_oracle.physical_model(schema,truth)
    p=schema['parameter'][0]
    mask={i for i,v in enumerate(schema['active'])if truth[v]}
    used={h for word in physical['inputs']for h in word}
    assert independent(mask,p)and used<=mask and len(mask)<=p//2
    assert physical['inputs'][0][0]==0
    assert literal_decode(schema['rows'],physical['key'],schema['parameter'][:3])==physical['inputs']
    physical.update(read_set=sorted(mask),used_read_set=sorted(used))
    return physical
