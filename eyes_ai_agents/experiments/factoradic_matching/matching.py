"""Deterministic unweighted Edmonds augmenting-path blossom matching."""
from collections import deque

def maximum_matching(adj):
    n=len(adj);mate=[-1]*n
    assert all(v!=u and u in adj[v] for u in range(n) for v in adj[u])
    def augment(root):
        parent=[-1]*n;base=list(range(n));used=[False]*n
        queue=deque([root]);used[root]=True
        def lca(a,b):
            path=set()
            while True:
                a=base[a];path.add(a)
                if mate[a]==-1:break
                a=parent[mate[a]]
            while True:
                b=base[b]
                if b in path:return b
                b=parent[mate[b]]
        def mark(v,b,child,blossom):
            while base[v]!=b:
                blossom[base[v]]=blossom[base[mate[v]]]=True
                parent[v]=child;child=mate[v];v=parent[mate[v]]
        while queue:
            v=queue.popleft()
            for u in adj[v]:
                if base[v]==base[u] or mate[v]==u:continue
                if u==root or (mate[u]!=-1 and parent[mate[u]]!=-1):
                    b=lca(v,u);blossom=[False]*n
                    mark(v,b,u,blossom);mark(u,b,v,blossom)
                    for i in range(n):
                        if blossom[base[i]]:
                            base[i]=b
                            if not used[i]:used[i]=True;queue.append(i)
                elif parent[u]==-1:
                    parent[u]=v
                    if mate[u]==-1:
                        current=u
                        while current!=-1:
                            previous=parent[current];nextv=mate[previous] if previous!=-1 else -1
                            mate[current]=previous
                            if previous!=-1:mate[previous]=current
                            current=nextv
                        return True
                    nextv=mate[u];used[nextv]=True;queue.append(nextv)
        return False
    for root in range(n):
        if mate[root]==-1:augment(root)
    assert all(mate[v]==-1 or (mate[mate[v]]==v and mate[v] in adj[v]) for v in range(n))
    return [(v,u) for v,u in enumerate(mate) if v<u]

def components(adj,removed=()):
    unseen=set(range(len(adj)))-set(removed);out=[]
    while unseen:
        start=min(unseen);unseen.remove(start);stack=[start];component=[]
        while stack:
            v=stack.pop();component.append(v)
            for u in adj[v]:
                if u in unseen:unseen.remove(u);stack.append(u)
        out.append(sorted(component))
    return out
