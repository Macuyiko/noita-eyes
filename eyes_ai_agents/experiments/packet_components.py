from column_orbit import *
from collections import defaultdict
V=Path(__file__)
ev={'E2':[67],'W1':[25,60]}
pos={};obs=defaultdict(list)
for k,ts in ev.items():
    for i,c in enumerate(D[k]):
        ticks=[-1]+[t for t in ts if t<i]+[i]
        ds=[b-a-1 for a,b in zip(ticks,ticks[1:])]
        pos[k,i]=[c]+ds+[-1]*(3-len(ds))
        if i not in ts:obs[c].append(pos[k,i])
todo=[(pos[u],pos[v]) for u,v,d in fixed]+[(pos[g[0]],pos[v]) for g in (cells[35],cells[43]) for v in g[1:]]
def f(v):
    c,a,b,d=v
    z=f'm(r{c}-{a})'
    for t in (b,d):
        if t>=0:z=f'm(p[{z}]-{t})'
    return z
def g(h,v):
    c,a,b,d=v
    for t in (d,b):
        if t>=0:h=f'q[m({h}+{t})]'
    return f'm({h}+{a})'
out=['mask H=1,U=0; if(!p[0])return false;']
seen=set()
def place(v,z,fail):
    c=v[0]
    if c in seen:
        out.append(f'if(r{c}!={z}){fail};')
        return
    seen.add(c)
    out.append(f'int r{c}={z};if(U>>r{c}&1){fail};U|=mask(1)<<r{c};')
    for w in obs[c]:
        out.append('{int h='+f(w)+';if(!h||h==p[0])'+fail+';H|=mask(1)<<h;}')
    out.append('if(H&(H>>1))'+fail+';')
def propagate(fail):
    while True:
        for i,(a,b) in enumerate(todo):
            if a[0] in seen or b[0] in seen:
                todo.pop(i)
                if a[0] not in seen:a,b=b,a
                place(b,g(f(a),b),fail);break
        else:return
for k,ts in ev.items():
    for i in ts:
        v=pos[k,i];place(v,g('0',v),'return false')
propagate('return false')
out.append('mask H0=H,U0=U;')
for c in [23,64,5,21]+sorted(obs,key=lambda x:-len(obs[x])):
    if c in seen:continue
    out.append('{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;')
    place([c],'z','continue')
    propagate('continue')
    out.append('ok=true;break;}if(!ok)return false;}')
assert not todo
out.append('return true;')
V.with_suffix('.inc').write_text('\n'.join(out))
