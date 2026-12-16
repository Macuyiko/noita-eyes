from prepare import HERE
def masks(file):
    data={}
    for line in (HERE/file).read_text().splitlines():
        d,s,k,*values=map(int,line.split())
        data[d,s]=k,[(a<<64)|b for a,b in zip(values[::2],values[1::2])]
    return data
def merged(cap):
    widest=masks('eyes.masks');sub=masks(f'cap{cap}.masks')
    return {ds: (sub[ds][0],[a&b for a,b in zip(sub[ds][1],v)]) if ds in sub else (min(k,cap),v) for ds,(k,v) in widest.items()}
if __name__=='__main__':
    with (HERE/'second.in').open('w') as out:
        for (d,s),(k,v) in merged(26).items():
            for mode in [2,3]:
                for pos in range(83):
                    if (v[mode-1]>>pos)&1:print(d,s,k,mode,pos,-1,file=out)
