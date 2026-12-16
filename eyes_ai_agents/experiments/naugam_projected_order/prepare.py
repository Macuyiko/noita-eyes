from run import *
n,i,m,j,l=SPECS[1][1:]
f=list(dict(zip(C[n][i:i+l],C[m][j:j+l])).items())
with (HERE/'construct.in').open('w') as fh:
    for row in [C[n][:i],C[m][:j]]:print(len(row),*row,file=fh)
    print(len(f),file=fh)
    for a,b in f:print(a,b,file=fh)
