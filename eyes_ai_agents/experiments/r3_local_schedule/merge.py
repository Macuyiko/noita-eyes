from pathlib import Path
import sys
p=Path(__file__).resolve().parent
def collect(tag,source):
    rows=[list(map(int,l.split()[1:])) for l in (p/(tag+'.in')).read_text().splitlines()]
    keys={tuple(map(int,l.split()[:3])):[[3]*len(r) for r in rows] for l in (p/(tag+'.jobs')).read_text().splitlines()}
    overflow=0
    for match in source:
        i,s,k,a,b,t,n,nodes = map(int,match[:8])
        key=(i,s,k)
        assert rows[a][:t]==rows[b][:t] and rows[a][t]!=rows[b][t]
        assert len(match[8])==len(match[9])==n
        if nodes>200000:overflow+=1;assert match[8]==match[9]=='3'*n
        for pidx,mask in ((a,match[8]),(b,match[9])):
            for offset,val in enumerate(mask):keys[key][pidx][t+offset]&=int(val)
    def line(key,flags):
        return ' '.join([*map(str,key),*(''.join(map(str,r)) for r in flags)])
    (p/(tag+'.mask')).write_text('\n'.join(line(k,v) for k,v in keys.items()))
    return overflow
if __name__=='__main__':
    print('target capped',collect('eyes',map(str.split,(p/'fork8.out').read_text().splitlines())))
