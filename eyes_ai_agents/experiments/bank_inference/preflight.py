import hashlib
import json
from pathlib import Path
import random
import kernel

HERE=Path(__file__).resolve().parent
def mechanical(deck,k,row):
    d=list(deck);slots=[]
    for c in row:p=d.index(c);slots.append(p);d.pop(p);d.insert(k,c)
    return slots
def repeat_cells(rows,n,H):
    cells=[]
    for i,row in enumerate(rows):
        inv={t:t for t in range(n) if t!=H};top=H;seen=set()
        for j,c in enumerate(row):
            assert c!=top
            token=next(t for t,v in inv.items() if v==c);inv[token]=top;top=c
            if token in seen:cells.append((i,j))
            seen.add(token)
    return cells
def main():
    rng=random.Random(9101);records=[]
    for i in range(64):
        deck=list(range(5));rng.shuffle(deck);k=rng.randrange(5);H=deck[k];rows=[]
        for _ in range(2):
            d=list(deck);row=[]
            for __ in range(12):p=rng.choice([x for x in range(5) if x!=k]);c=d.pop(p);row.append(c);d.insert(k,c)
            rows.append(row)
        order=[b for b in range(5) if b!=H];events,unique=kernel.prepare(rows,5,H,order);cells=repeat_cells(rows,5,H)
        assert sorted((i,j) for _,__,___,i,j in events)==cells
        costs=[]
        for mask in range(0,16,2):
            left=[b for j,b in enumerate(order) if mask>>j&1];right=[b for b in order if b not in left];d=left+[H]+right;depth=len(left)
            slots=[mechanical(d,depth,row) for row in rows];expected=len({slots[i][j] for i,j in cells})
            assert kernel.cost(mask,unique)==expected;costs.append(expected)
        records.append(dict(rows=rows,H=H,label_order=order,all8costs=costs))
    out=HERE/'results';out.mkdir()
    record=dict(status='PASS',seed=9101,cases=records,hashes={p:hashlib.sha256((HERE/p).read_bytes()).hexdigest() for p in ['PROTOCOL.md','kernel.py','preflight.py']})
    with (out/'preflight.json').open('x',encoding='utf-8') as f:json.dump(record,f,indent=2)
    print('PASS64degree5fixtures x8physicalbankassignments')
if __name__=='__main__':main()
