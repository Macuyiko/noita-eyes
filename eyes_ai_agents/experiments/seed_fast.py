from column_orbit import *
from fresh_clock import components
V=Path(__file__);J=V.with_name('risk_pair.json')
jobs=[x for x in json.loads(J.read_bytes())['results'] if 'key'in x]
links=[(u,v) for u,v,d in fixed]+[(g[0],x) for g in cells.values() for x in g[1:]]+[(('E2',27),('E2',33))]
cc=components([(get(u),get(v)) for u,v in links])
big=set(max(cc,key=len))
def generate(idx):
    x=jobs[idx];tr=dict(x['events'])
    seed={get((k,t)):t for k,t in tr.items()}
    todo=links[:]
    obs={c:[] for c in range(83)}
    for k,t in tr.items():
        for i,c in enumerate(D[k]):obs[c].append((k,i))
    def head(u):
        k,t=u;a=tr[k];c=get(u)
        if t<=a:return f'm(r{c}-{t})'
        return f'm(p[m(r{c}-{a})]-{t-a-1})'
    def back(u,z):
        k,t=u;a=tr[k]
        if t<=a:return f'm({z}+{t})'
        return f'm(q[m({z}+{t-a-1})]+{a})'
    visited=set();out=[]
    fail='return false;'
    def place(c,r):
        if c in visited:
            out.append(f'if(r{c}!={r}){{{fail}}}')
            return
        visited.add(c)
        out.append(f'int r{c}={r};if(U>>r{c}&1){{{fail}}}U|=bit(r{c});')
        for u in obs[c]:
            k,t=u
            if t==tr[k]:continue
            out.append('{int h='+head(u)+';if(!h||h==p[0]){'+fail+'}H|=bit(h);}')
        if 48 in visited:out.append('if(((H>>1)&H)&~bit(m(r48-29))){'+fail+'}')
        else:out.append('if(pop((H>>1)&H)>1){'+fail+'}')
    out.append(f'bool f{idx}(int*p,int*q){{mask H=1,U=0;if(!p[0])return false;')
    for c,t in seed.items():place(c,t)
    free=not (visited&big)
    if free:
        a,b=tr['W1'],tr['E2']
        assert a==60
        table=[]
        for zero in range(83):
            valid=[]
            for z in range(83):
                r={**seed,48:z,64:(z+5)%83,52:(z-1)%83,24:(z+10)%83}
                if len(set(r.values()))!=len(r):continue
                h={(r[c]-t)%83 for c in r for k,t in obs[c] if t<tr[k]}
                if b==63:h.add((zero-51)%83)
                if h&{0,zero}:continue
                if any(i-1 in h|{0} and i!=(z-28)%83 for i in h):continue
                valid.append(z)
            table.append([len(valid)]+valid)
        print('sizes',min(map(len,table)),sum(map(len,table))//83,max(map(len,table)))
        out.append('static const unsigned char valid[83][84]={'+','.join('{'+','.join(map(str,v))+'}' for v in table)+'};')
        out.append('mask H0=H,U0=U;auto v=valid[p[0]];for(int u=1;u<=v[0];u++){int z=v[u];H=H0;U=U0;')
        out.append(f'int w=m(z-55),e=m(z+5-{b});')
        out.append('for(int i=0;i<3;i++){w=m(p[w]-29);e=q[m(e+39)];}')
        out.append(f'if(m(w-5-{b-60})!=e)continue;')
        fail='continue;'
        place(48,'z')
    while True:
        candidates=[]
        for i,(u,v) in enumerate(todo):
            if get(u) not in visited:u,v=v,u
            if get(u) in visited:
                c=get(v)
                score=(c in visited, c==48, len(obs[c]),v[1]<=tr[v[0]])
                candidates.append((score,i,u,v))
        if not candidates:break
        _,i,u,v=max(candidates)
        todo.pop(i)
        place(get(v),back(v,head(u)))
    assert big<=visited
    out.append('if(pop(H)<=37)return true;')
    if free:out.append('}')
    out.append('return false;}')
    print(idx,tr,free,len(visited))
    return '\n'.join(out)
if __name__=='__main__':
    text='\n'.join(generate(i) for i in range(len(jobs)))
    text+='\nbool (*check[])(int*,int*)={'+','.join('f'+str(i) for i in range(len(jobs)))+'};\n'
    V.with_suffix('.inc').write_text(text)
    V.with_suffix('.txt').write_text('\n'.join(str(i)+' '+' '.join(map(str,x['key'][1])) for i,x in enumerate(jobs)))
