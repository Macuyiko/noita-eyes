import hashlib,time
import z3

class BuildLimit(Exception):pass

def build(job):
    start=time.monotonic();n=job['degree'];width=n.bit_length();sort=z3.BitVecSort(width);zero=z3.BitVecVal(0,width)
    solver=z3.Solver();solver.set(timeout=job['timeout_ms'],max_memory=1536,random_seed=361)
    alphabet=sorted(set(''.join(job['plain'].values())));assert len(alphabet)<=n
    functions={};inverses={};frames={};frame_inverses={};assertions=0
    def permutation(name):
        nonlocal assertions
        f=z3.Function(name,sort,sort);g=z3.Function(name+'_inverse',sort,sort)
        for value in range(n):
            point=z3.BitVecVal(value,width)
            solver.add(z3.ULT(f(point),z3.BitVecVal(n,width)),z3.ULT(g(point),z3.BitVecVal(n,width)),g(f(point))==point,f(g(point))==point);assertions+=4
        return f,g
    for index,char in enumerate(alphabet):functions[char],inverses[char]=permutation('p'+str(index))
    solver.add(z3.Distinct([functions[c](zero) for c in alphabet]));assertions+=1
    for index,name in enumerate(job['plain']):frames[name],frame_inverses[name]=permutation('frame'+str(index))
    trie={};expressions=[zero];ends={}
    for name,text in job['plain'].items():
        assert text and len(text)==len(job['raw'][name]);ends[name]=[0]
        for t in range(1,len(text)):
            node=0
            for char in reversed(text[1:t+1]):
                key=(node,char)
                if key not in trie:
                    if len(expressions)>=100000:raise BuildLimit('TRIE_VERTEX_CAP')
                    if time.monotonic()-start>60:raise BuildLimit('BUILD_SOFT_TIME')
                    trie[key]=len(expressions);expressions.append(functions[char](expressions[node]))
                node=trie[key]
            ends[name].append(node)
        for node,label in zip(ends[name],job['raw'][name]):solver.add(frames[name](expressions[node])==z3.BitVecVal(label,width));assertions+=1
    return solver,functions,inverses,frames,frame_inverses,dict(trie_vertices=len(expressions),assertions=assertions,width=width,build_seconds=time.monotonic()-start)

def solve(job,export_path=None):
    solver,functions,inverses,frames,frame_inverses,meta=build(job)
    if export_path is not None:
        formula=solver.sexpr().encode()
        if len(formula)>64*1024**2:raise BuildLimit('FORMULA_BYTE_CAP')
        export_path.write_bytes(formula);meta['formula_sha256']=hashlib.sha256(formula).hexdigest();meta['formula_bytes']=len(formula)
    began=time.monotonic();answer=solver.check();meta['native_seconds']=time.monotonic()-began
    if answer==z3.unknown:return dict(status='UNKNOWN',reason=solver.reason_unknown(),**meta)
    if answer==z3.unsat:return dict(status='NATIVE_UNSAT_UNCERTIFIED',**meta)
    model=solver.model();n=job['degree']
    def table(f):return [model.eval(f(i),model_completion=True).as_long() for i in range(n)]
    perms={c:table(f) for c,f in functions.items()};inv={c:table(f) for c,f in inverses.items()};Qs={name:table(f) for name,f in frames.items()}
    initials={name:[Qs[name][inv[text[0]][j]] for j in range(n)] for name,text in job['plain'].items()}
    return dict(status='SAT',permutations=perms,inverses=inv,frames=Qs,frame_inverses={name:table(f) for name,f in frame_inverses.items()},initials=initials,**meta)
