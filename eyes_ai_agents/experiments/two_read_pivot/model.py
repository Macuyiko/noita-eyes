"""Direct inverse-position model; no imports from earlier frameworks."""
import itertools
from ortools.sat.python import cp_model


def build(rows, windows, n=13, auxiliaries=5, supplied=None):
    pairs=list(itertools.combinations(range(n),2));m=len(pairs)+auxiliaries
    model=cp_model.CpModel()
    chart=[model.new_int_var(0,m-1,f'q{c}') for c in range(m)]
    labels=[model.new_int_var(0,m-1,f'label{s}') for s in range(m)]
    model.add_inverse(chart,labels)
    for s in range(len(pairs),m-1):model.add(labels[s]<labels[s+1])
    members=[[model.new_bool_var(f'b{c}_{x}') for x in range(n)] for c in range(m)]
    normal=[model.new_bool_var(f'normal{c}') for c in range(m)]
    table=[[s,int(s<len(pairs))]+[int(s<len(pairs) and x in pairs[s]) for x in range(n)] for s in range(m)]
    for c in range(m):
        model.add_allowed_assignments([chart[c],normal[c]]+members[c],table)
        if supplied is not None:model.add(chart[c]==supplied[c])
    codes=[];states=[]
    for p,row in enumerate(rows):
        old=[model.new_constant(x) for x in range(n)];history=[old];ops=[]
        for t,c in enumerate(row):
            lo=model.new_int_var(0,n-1,f'l{p}_{t}');hi=model.new_int_var(0,n-1,f'h{p}_{t}')
            model.add(lo>=1).only_enforce_if(normal[c]);model.add(hi>lo).only_enforce_if(normal[c])
            model.add(lo==0).only_enforce_if(normal[c].Not());model.add(hi==0).only_enforce_if(normal[c].Not())
            code=model.new_int_var(0,n*n-1,f'op{p}_{t}');model.add(code==lo*n+hi);ops.append(code)
            new=[]
            for x in range(n):
                low=model.new_bool_var(f'low{p}_{t}_{x}');high=model.new_bool_var(f'high{p}_{t}_{x}')
                pivot=model.new_bool_var(f'pivot{p}_{t}_{x}')
                model.add(low+high==members[c][x])
                model.add(old[x]==lo).only_enforce_if(low);model.add(old[x]==hi).only_enforce_if(high)
                model.add(old[x]==0).only_enforce_if(pivot);model.add(old[x]!=0).only_enforce_if(pivot.Not())
                v=model.new_int_var(0,n-1,f's{p}_{t+1}_{x}');new.append(v)
                model.add(v==0).only_enforce_if(low)
                model.add(v==lo).only_enforce_if(high)
                model.add(v==hi).only_enforce_if([pivot,normal[c]])
                model.add(v==old[x]).only_enforce_if([members[c][x].Not(),pivot.Not()])
                model.add(v==old[x]).only_enforce_if(normal[c].Not())
            old=new;history.append(old)
        codes.append(ops);states.append(history)
    for a,s,b,t,length in windows:
        for k in range(length):
            model.add(codes[a][s+k]==codes[b][t+k])
            if rows[a][s+k]!=rows[b][t+k]:
                model.add(normal[rows[a][s+k]]==1);model.add(normal[rows[b][t+k]]==1)
    return model,dict(chart=chart,codes=codes,states=states)
