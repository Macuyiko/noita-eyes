"""Factored header-rank phase CNF; no corpus or native solver dependency."""
def build(rows,n=83,cap=37):
    Q=[[1+c*n+r for r in range(n)] for c in range(n)];nextvar=n*n;U=list(range(nextvar+1,nextvar+n+1));nextvar+=n;B=[];clauses=[];counters=[]
    for _ in rows:B.append(list(range(nextvar+1,nextvar+n+1)));nextvar+=n
    def atmost(xs,k):
        nonlocal nextvar
        if k>=len(xs):return
        if k==0:clauses.extend([[-x] for x in xs]);return
        cells=[]
        for _ in range(len(xs)-1):cells.append(list(range(nextvar+1,nextvar+k+1)));nextvar+=k
        counters.append({'inputs':xs[:],'cap':k,'cells':cells})
        for i in range(len(xs)-1):
            clauses.append([-xs[i],cells[i][0]])
            if i:
                for j in range(k):clauses.append([-cells[i-1][j],cells[i][j]])
                for j in range(1,k):clauses.append([-xs[i],-cells[i-1][j-1],cells[i][j]])
        for i in range(1,len(xs)):clauses.append([-xs[i],-cells[i-1][k-1]])
    for xs in Q:clauses.append(xs[:]);atmost(xs,1)
    for r in range(n):xs=[Q[c][r] for c in range(n)];clauses.append(xs);atmost(xs,1)
    atmost(U,cap)
    for xs in B:atmost(xs,cap)
    clauses.append([Q[0][0]])
    for m,row in enumerate(rows):
        h=row[0]
        for r in range(n):
            for z in range(n):
                clauses.append([-Q[h][r],-B[m][z],U[(z-r)%n]]);clauses.append([-Q[h][r],B[m][z],-U[(z-r)%n]])
        for t,c in enumerate(row[1:]):
            for r in range(n):clauses.append([-Q[c][r],B[m][(r-t)%n]])
    return {'n':n,'cap':cap,'Q':Q,'U':U,'B':B,'counters':counters,'variables':nextvar,'clauses':clauses}
def assignment(ctx,rows,q,S):
    values=[False]*(ctx['variables']+1);n=ctx['n']
    for c,r in enumerate(q):values[ctx['Q'][c][r]]=True
    for s in S:values[ctx['U'][s]]=True
    for row,bs in zip(rows,ctx['B']):
        for z,v in enumerate(bs):values[v]=(z-q[row[0]])%n in S
    for counter in ctx['counters']:
        used=0
        for i,cells in enumerate(counter['cells']):
            used+=values[counter['inputs'][i]]
            for j,v in enumerate(cells):values[v]=used>=j+1
    return values
def dimacs(ctx):return ('p cnf %d %d\n'%(ctx['variables'],len(ctx['clauses']))+''.join(' '.join(map(str,c))+' 0\n' for c in ctx['clauses'])).encode()
