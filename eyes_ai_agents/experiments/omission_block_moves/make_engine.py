"""Generate a local derivative; original current experiment remains read-only."""
from pathlib import Path
P=Path(__file__).resolve().parent;old=(P.parent/'keyed_previous_omission/engine.py').read_text()
start=old.index('        else:\n            if kind==1:u=')
end=old.index('        length=0',start)
replacement='''        else:
            if kind==3:
                oldC=C.copy();oldF=F.copy()
                a=np.random.randint(84);b=np.random.randint(84);c=np.random.randint(84)
                while a==b or a==c or b==c:
                    a=np.random.randint(84);b=np.random.randint(84);c=np.random.randint(84)
                cuts=np.sort(np.array([a,b,c]));a=cuts[0];b=cuts[1];c=cuts[2]
                C=np.concatenate((C[:a],C[b:c],C[a:b],C[c:]))
                F=np.concatenate((F[:a],F[b:c],F[a:b],F[c:]))
                for j in range(83):q[C[j]]=j
            else:
                if kind==1:u=np.random.randint(82);v=u+1
                else:
                    u=np.random.randint(83);v=np.random.randint(83)
                    while v==u:v=np.random.randint(83)
                left=C[u];right=C[v];C[u]=right;C[v]=left;q[left]=v;q[right]=u
'''
new=old[:start]+replacement+old[end:]
needle='            if kind>0:C[u]=left;C[v]=right;q[left]=u;q[right]=v'
assert new.count(needle)==1
new=new.replace(needle,'''            if kind==1 or kind==2:C[u]=left;C[v]=right;q[left]=u;q[right]=v
            elif kind==3:
                C=oldC;F=oldF
                for j in range(83):q[C[j]]=j''')
new=new.replace('    for step in range(steps):','    oldC=C.copy();oldF=F.copy()\n    for step in range(steps):')
(P/'engine.py').write_text('"""N156 derivative: kind3 exchanges aligned C/Fblocks, see PLAN.md."""\n'+new)
print('Generated block-move engine; old input unchanged')
