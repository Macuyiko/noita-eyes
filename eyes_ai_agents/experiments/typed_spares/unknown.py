from digits import *
def groups(rows,ms,trim):
    own=list(range(83))
    for m,(a,i,b,j,n) in enumerate(spec):
        if ms>>m&1:
            for k in range(trim,n):
                x,y=own[rows[a][i+k]],own[rows[b][j+k]];own=[x if z==y else z for z in own]
    return [sorted(v for v in range(83) if own[v]==x) for x in sorted(set(own))]
if __name__=='__main__':
    rows=list(load_corpus().values())
    for m in [1,2,4,3,5,6,7]:
        gs=groups(rows,m,1);print(m,len(gs),sorted(map(len,gs),reverse=True)[:5])
