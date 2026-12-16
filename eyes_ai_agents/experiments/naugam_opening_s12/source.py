import random
from oracle import encrypt

def generate(actual):
    seed=888000;parameter=[83,29,12,41];rng=random.Random(seed);key=[None]*83
    for q,c in [(71,66),(59,5)]+[(i,row[0])for i,row in enumerate(actual)]:
        assert key[q]is None;key[q]=c
    assert len({c for c in key if c is not None})==11
    remaining=sorted(set(range(83))-{c for c in key if c is not None});rng.shuffle(remaining)
    free=[q for q,c in enumerate(key)if c is None]
    for q,c in zip(free,remaining):key[q]=c
    words=[[i,0,0]+[rng.randrange(41)for _ in range(len(row)-3)]for i,row in enumerate(actual)]
    rows=encrypt(words,key,parameter)
    assert all(row[:3]==target[:3]for row,target in zip(rows,actual))
    assert {c for row in rows for c in row}==set(range(83))
    assert not any(a==b for row in rows for a,b in zip(row,row[1:]))
    return dict(seed=seed,parameter=parameter,key=key,words=words,rows=rows,
                exposed_actual_opening_used=True,matching='first3perpanel/lengths/no doubles/all83labels')
