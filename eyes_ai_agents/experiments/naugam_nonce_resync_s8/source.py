import collections,random
from oracle import encrypt

def generate(actual,parameter,seed):
    p,d,s,k=parameter;assert [p,d,s,k]==[83,33,8,41]
    rng=random.Random(seed);key=[None]*p;origin={};states=[list(range(p))for _ in actual];words=[[]for _ in actual]
    def update(i,h):
        a=states[i];q=(h+d)%p;a[h],a[q]=a[q],a[h];states[i]=a[-s:]+a[:-s];words[i].append(h)
    nonce_heads=[k+i for i in range(len(actual))];assert all(h<p for h in nonce_heads)
    for i,row in enumerate(actual):
        h=nonce_heads[i];key[h]=row[0];origin[row[0]]=h;update(i,h)
    fixed_bindings=[[15,66],[81,5]]
    for q,c in fixed_bindings:
        assert key[q]is None and c not in origin;key[q]=c;origin[c]=q
    construction=[]
    for t in range(1,6):
        groups=collections.defaultdict(list)
        for i,row in enumerate(actual):groups[row[t]].append(i)
        for code,panels in sorted(groups.items()):
            if code not in origin:
                options=[h for h in range(k)if len({states[i][h]for i in panels})==1 and key[states[panels[0]][h]]is None]
                assert options,('constructor has no legal common token',t,code)
                h=options[0];q=states[panels[0]][h];key[q]=code;origin[code]=q;heads=[h]*len(panels)
            else:heads=[states[i].index(origin[code])for i in panels];assert all(h<k for h in heads)
            construction.append(dict(raw=t,code=code,panels=panels,heads=heads,origin=origin[code]))
            for i,h in zip(panels,heads):update(i,h)
    remaining=sorted(set(range(p))-set(origin));rng.shuffle(remaining)
    for q,c in zip([q for q,c in enumerate(key)if c is None],remaining):key[q]=c
    for i,row in enumerate(actual):words[i]+=[rng.randrange(k)for _ in range(len(row)-6)]
    rows=encrypt(words,key,[p,d,s,k])
    assert all(row[:6]==target[:6]for row,target in zip(rows,actual))
    assert {c for row in rows for c in row}==set(range(p))
    assert {c for row in rows for c in row[1:]}==set(range(p))
    assert {h for word in words for h in word[1:]}==set(range(k))
    assert not any(a==b for row in rows for a,b in zip(row[1:],row[2:]))
    assert all(word[1]==23 for word in words)
    assert [word[2]for word in words]==[14]*7+[31,14]
    assert len({words[i][3]for i in range(3,9)})==1
    return dict(seed=seed,parameter=[p,d,s,k],key=key,words=words,rows=rows,construction=construction,
                exposed_actual_prefix_used=54,nonce_heads=nonce_heads,header_to_body_doubles=sum(row[0]==row[1]for row in rows),
                fixed_bindings=fixed_bindings,selection='fixed root15=66/root81=5 then first common unused root token; nonce K..K+8; one seed/no resampling')
