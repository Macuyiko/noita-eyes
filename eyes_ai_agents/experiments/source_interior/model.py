"""Source-policy optional initial identity; separate derivative of N79."""
import hashlib
import time
from ortools.sat.python import cp_model


def build(rows,n,cap):
    m=cp_model.CpModel()
    p=[m.NewIntVar(0,n-1,f'initial_{c}') for c in range(n)]
    m.AddAllDifferent(p)
    k=m.NewIntVar(0,(n-1)//2,'insertion_depth_mirror_gauge')
    active=[m.NewBoolVar(f'active_{i}') for i in range(n)]
    m.Add(sum(active)<=cap)
    center=[];left=[]
    for c in range(n):
        h=m.NewBoolVar(f'center_{c}');b=m.NewBoolVar(f'initial_left_{c}')
        m.Add(p[c]==k).OnlyEnforceIf(h);m.Add(p[c]!=k).OnlyEnforceIf(h.Not())
        m.Add(p[c]<k).OnlyEnforceIf(b);m.Add(p[c]>=k).OnlyEnforceIf(b.Not())
        center.append(h);left.append(b)
    ands={}
    def conjunction(lits):
        if any(isinstance(x,int) and x==0 for x in lits):return 0
        lits=[x for x in lits if not isinstance(x,int)]
        if not lits:return 1
        if len(lits)==1:return lits[0]
        key=tuple(sorted(x.Index() for x in lits))
        if key not in ands:
            z=m.NewBoolVar('and_'+str(len(ands)))
            m.AddBoolAnd(lits).OnlyEnforceIf(z)
            m.AddBoolOr([x.Not() for x in lits]).OnlyEnforceIf(z.Not())
            ands[key]=z
        return ands[key]
    comparisons={};closer={}
    def before(a,b):
        if a>b:return before(b,a).Not()
        key=(a,b)
        if key not in comparisons:
            z=m.NewBoolVar(f'before_{a}_{b}')
            m.Add(p[a]<p[b]).OnlyEnforceIf(z);m.Add(p[a]>p[b]).OnlyEnforceIf(z.Not())
            comparisons[key]=z
        return comparisons[key]
    def initial_closer(u,c):
        key=(u,c)
        if key not in closer:
            a=conjunction([left[u],before(c,u)])
            b=conjunction([left[u].Not(),center[u].Not(),before(u,c)])
            closer[key]=(a,b)
        return closer[key]
    total=sum(map(len,rows));parents=list(range(total))
    def find(a):
        while parents[a]!=a:
            parents[a]=parents[parents[a]];a=parents[a]
        return a
    def unite(a,b):parents[find(a)]=find(b)
    offset=0
    for row in rows:
        last={}
        for t,c in enumerate(row):
            if c in last:
                assert last[c]<t-1,'model excludes adjacent raw doubles'
                unite(offset+t,offset+last[c]+1)
            last[c]=t
        offset+=len(row)
    sidevars={r:m.NewBoolVar(f'left_side_{r}') for r in sorted({find(a) for a in range(total)})}
    sides=[sidevars[find(a)] for a in range(total)]
    equalities={}
    def equal(a,b):
        if a.Index()==b.Index():return 1
        key=tuple(sorted([a.Index(),b.Index()]))
        if key not in equalities:
            z=m.NewBoolVar('same_side_'+str(len(equalities)))
            m.Add(a==b).OnlyEnforceIf(z);m.Add(a!=b).OnlyEnforceIf(z.Not())
            equalities[key]=z
        return equalities[key]
    offset=0;slots=[];ranks=[]
    for ri,row in enumerate(rows):
        last={};row_slots=[]
        for t,c in enumerate(row):
            s=sides[offset+t]
            terms=[]
            if c in last:
                u=last[c]
                terms=[equal(s,sides[offset+v+1]) for x,v in last.items() if u<v<t-1]
            else:
                m.Add(s==left[c]).OnlyEnforceIf(center[c].Not())
                if t>0:m.Add(s==sides[offset]).OnlyEnforceIf(center[c])
                terms=[equal(s,sides[offset+v+1]) for x,v in last.items() if v<t-1]
                unseen=[u for u in range(n) if u not in last and u!=c]
                for u in unseen:terms.extend(initial_closer(u,c))
                if t:
                    initial_center_unseen=m.NewBoolVar(f'unseen_center_{ri}_{t}')
                    m.Add(initial_center_unseen==sum(center[u] for u in unseen))
                    terms.append(conjunction([initial_center_unseen,equal(s,sides[offset])]))
            r=m.NewIntVar(0,n-1,f'rank_{ri}_{t}')
            if t==0:
                m.Add(r==0).OnlyEnforceIf(center[c])
                m.Add(r==1+sum(terms)).OnlyEnforceIf(center[c].Not())
            else:
                m.Add(r==1+sum(terms))
            slot=m.NewIntVar(0,n-1,f'slot_{ri}_{t}')
            m.Add(slot==k-r).OnlyEnforceIf(s);m.Add(slot==k+r).OnlyEnforceIf(s.Not())
            m.AddElement(slot,active,1)
            row_slots.append(slot);ranks.append(r);last[c]=t
        slots.append(row_slots);offset+=len(row)
    return m,p,k,active,slots,{'side_classes':len(sidevars),'same_side_terms':len(equalities),
                              'initial_pair_comparisons':len(comparisons),'conjunctions':len(ands)}


def solve(rows,n,cap,seed,wall=60,deterministic=30,journal=None):
    started=time.monotonic()
    if journal:journal('BUILD_ENTER')
    m,p,k,active,slots,counts=build(rows,n,cap)
    if journal:journal('BUILD_EXIT')
    proto=str(m.Proto()).encode()
    solver=cp_model.CpSolver()
    solver.parameters.num_workers=1
    solver.parameters.random_seed=seed&0x7fffffff
    solver.parameters.max_time_in_seconds=wall
    solver.parameters.max_deterministic_time=deterministic
    if journal:journal('SOLVE_ENTER')
    status=solver.Solve(m)
    if journal:journal('SOLVE_EXIT')
    response=solver.ResponseProto()
    result={'status':solver.StatusName(status),'wall_seconds':solver.WallTime(),
            'deterministic_time':response.deterministic_time,'conflicts':solver.NumConflicts(),
            'branches':solver.NumBranches(),'seed':seed&0x7fffffff,'workers':1,
            'wall_limit':wall,'deterministic_limit':deterministic,'model_counts':counts,
            'model_proto_text_sha256':hashlib.sha256(proto).hexdigest(),'model_proto_text_bytes':len(proto),
            'model_stats':m.ModelStats(),'response_stats':solver.ResponseStats(),
            'whole_worker_seconds':time.monotonic()-started,'key':None}
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        deck=[None]*n
        for c,v in enumerate(p):deck[solver.Value(v)]=c
        result['key']={'deck':deck,'depth':solver.Value(k),'active':[i for i,a in enumerate(active) if solver.Value(a)],
                       'prefix_slots':[[solver.Value(v) for v in row] for row in slots]}
    return result
