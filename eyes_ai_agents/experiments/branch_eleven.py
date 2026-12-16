from branch_phase import *
P=Path(__file__)
def build(d,t=60,u=25,z=10):
    sites=[(0,3,'E1'),(0,6,'W2'),(0,6,'W3'),(0,z,'E3'),(0,21,'E4'),(0,21,'E5'),(1,25,'E1'),(1,u,'E2'),(1,t,'W1')]
    charts=[('W4',1,len(d['W4'])),('W1',4,t)]+[(k,i+1,len(d[k]))for _,i,k in sites[1:]]
    req=defaultdict(set)
    for n,(k,a,b) in enumerate(charts):
        for i in range(a,b):req[n,d[k][i]].add((i,1))
    for j,(n,i,k) in enumerate(sites,1):
        for a in range(charts[n][1],i):req[n,d[k][a]].add((a,1))
        req[n,d[k][i]].add((i,2));req[j,d[k][i]].add((i+1,0))
    def chart(k,i):
        return next(n for n,(l,a,b)in enumerate(charts)if k==l and a<=i<b)
    adj=defaultdict(list)
    for (k,i),(l,j) in weak(d):
        x=(chart(k,i),d[k][i]);y=(chart(l,j),d[l][j])
        adj[x].append((y,i-j));adj[y].append((x,j-i))
    seen=set();groups=[]
    for x in req:
        if x in seen:continue
        pos={x:0};stack=[x]
        while stack:
            a=stack.pop();seen.add(a)
            for y,h in adj[a]:
                if y in pos:assert pos[y]==pos[a]+h
                else:pos[y]=pos[a]+h;stack.append(y)
        items=sorted(set((s+pos[y],b)for y in pos for s,b in req[y]))
        groups.append((pos,items))
    lines=[str(len(groups))]
    for pos,items in groups:
        lines.append(f'{len(pos)} {len(items)} '+' '.join(f'{n} {c} {h}'for (n,c),h in pos.items())+' '+' '.join(f'{i} {b}'for i,b in items))
    return sites,charts,'\n'.join(lines)
if __name__=='__main__':
    data=[build(D,t,u,z)[2]for t in range(60,64)for u in (25,26,27) for z in (10,11,12)]
    P.with_suffix('.in').write_text(str(len(data))+'\n'+'\n'.join(data)+'\n')
