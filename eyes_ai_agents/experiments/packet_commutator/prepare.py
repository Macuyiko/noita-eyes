from check import HERE,load_corpus
c=load_corpus()
for trim in (0,1):
    edges=[]
    for op,(a,i,b,j,n) in enumerate([('W1',29,'E2',34,28),('E1',33,'W1',33,17),('E4',68,'W4',71,34),('E2',39,'E2',74,32)]):
        edges.extend((op,x,y) for x,y in sorted(set(zip(c[a][i+trim:i+n],c[b][j+trim:j+n]))))
    (HERE/f'edges{trim}.in').write_text('\n'.join(' '.join(map(str,r)) for r in edges))
