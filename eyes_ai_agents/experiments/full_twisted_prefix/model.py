import itertools
from ortools.sat.python import cp_model


def parity(p):return sum(p[i]>p[j] for i in range(len(p)) for j in range(i+1,len(p)))%2
def parts(n,low=1):
    if not n:yield []
    for a in range(low,n+1):
        for t in parts(n-a,a):yield [a]+t
def canonical(part):
    p=[]
    for size in part:
        c=list(range(len(p),len(p)+size));p+=c[1:]+c[:1]
    return p


def build(rows,windows,n=9,aux=2,fixed=None):
    total=n*n+aux;model=cp_model.CpModel();slots=[model.new_int_var(0,total-1,f'q{c}') for c in range(total)]
    labels=[model.new_int_var(0,total-1,f'label{s}') for s in range(total)];model.add_inverse(slots,labels)
    for s in range(n*n,total-1):model.add(labels[s]<labels[s+1])
    left=[model.new_int_var(0,n-1,f'l{c}') for c in range(total)];right=[model.new_int_var(0,n-1,f'r{c}') for c in range(total)]
    normal=[model.new_bool_var(f'normal{c}') for c in range(total)];auxiliary=[model.new_bool_var(f'aux{c}') for c in range(total)]
    table=[[s,s//n,s%n,int(s//n!=s%n),0] for s in range(n*n)]+[[s,0,0,0,1] for s in range(n*n,total)]
    for c in range(total):
        model.add_allowed_assignments([slots[c],left[c],right[c],normal[c],auxiliary[c]],table)
        if fixed is not None:model.add(slots[c]==fixed[c])
    graph={c:set() for c in range(total)};edges=[];valid=True
    for a,s,b,t,l in windows:
        paired=list(zip(rows[a][s:s+l],rows[b][t:t+l]));m={};inv={}
        for c,d in paired:
            if (c in m and m[c]!=d) or (d in inv and inv[d]!=c):valid=False
            m[c]=d;inv[d]=c;graph[c].add(d);graph[d].add(c)
        edges.append(sorted(set(paired)))
    todo=set(graph);forced=set();components=[]
    while todo:
        comp={min(todo)};queue=list(comp)
        for c in queue:
            for d in graph[c]-comp:comp.add(d);queue.append(d)
        todo-=comp;components.append(sorted(comp))
        if len(comp)>n+aux:forced|=comp
    for c in forced:model.add(normal[c]==1)
    fixedeyes={c for c,d in edges[-1] if c==d};forcedfixed=len(fixedeyes&forced)
    last=dict(edges[-1]);noninv=any(x!=last.get(x) and last.get(x) in last and len({x,last[x],last[last[x]]})==3 for x in last)
    stutters=[]
    for part in parts(n):
        p=canonical(part);f=part.count(1);t=part.count(2);fixednormal=2*t if parity(p) else f*(f-1)
        if fixednormal<forcedfixed or fixednormal+f+aux<len(fixedeyes):continue
        if noninv and all(p[p[x]]==x for x in range(n)):continue
        stutters.append(p)
    actions=[];odd=[]
    for j,paired in enumerate(edges):
        p=[model.new_int_var(0,n-1,f'p{j}_{i}') for i in range(n)];model.add_all_different(p);actions.append(p)
        bit=model.new_bool_var(f'odd{j}');odd.append(bit);inversions=[]
        for x,y in itertools.combinations(range(n),2):
            v=model.new_bool_var(f'inv{j}_{x}_{y}');model.add(p[x]>p[y]).only_enforce_if(v);model.add(p[x]<p[y]).only_enforce_if(v.Not());inversions.append(v)
        model.add_modulo_equality(bit,sum(inversions),2)
        a,s,b,t,l=windows[j];model.add_modulo_equality(bit,sum(normal[c] for c in rows[a][:s]+rows[b][:t]),2)
        if j==len(edges)-1:
            if stutters:model.add_allowed_assignments(p,stutters)
            else:model.add_bool_or([])
        for c,d in paired:
            model.add(normal[c]==normal[d]);model.add(auxiliary[c]==auxiliary[d])
            model.add(slots[c]==slots[d]).only_enforce_if(auxiliary[c])
            x=model.new_int_var(0,n-1,f'x{j}_{c}_{d}');y=model.new_int_var(0,n-1,f'y{j}_{c}_{d}')
            model.add_element(left[c],p,x);model.add_element(right[c],p,y)
            model.add(left[d]==x).only_enforce_if([auxiliary[c].Not(),bit.Not()]);model.add(right[d]==y).only_enforce_if([auxiliary[c].Not(),bit.Not()])
            model.add(left[d]==y).only_enforce_if([auxiliary[c].Not(),bit]);model.add(right[d]==x).only_enforce_if([auxiliary[c].Not(),bit])
    if not valid:model.add_bool_or([])
    return model,dict(slots=slots,normal=normal,auxiliary=auxiliary,actions=actions,odd=odd,components=components,forced=sorted(forced),stutters=stutters)
