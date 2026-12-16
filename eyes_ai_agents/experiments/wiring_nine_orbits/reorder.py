from pathlib import Path
p=Path(__file__).resolve().parent
rows=iter((p/"families.txt").read_text().splitlines())
with (p/"reordered.txt").open('w') as f:
    for header in rows:
        print(header,file=f)
        i,n,ng,w,ne=map(int,header.split())
        for j in range(ng+1):print(next(rows),file=f)
        edges=[list(map(int,next(rows).split())) for j in range(ne)]
        for a,k,b in reversed(edges):
            print(b,[1,0,2][k],a,file=f)
