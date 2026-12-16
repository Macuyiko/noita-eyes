import itertools
import json
from collections import defaultdict
from pathlib import Path

from pysat.formula import CNF, IDPool
from pysat.solvers import Cadical195

from run import BASE, HERE, pattern, prepare, refinements, sha


def lookup(catalogue):
    allowed=defaultdict(set)
    for row in catalogue:
        for case in row['targets']:
            if case['key'] is not None:
                allowed[tuple(case['pattern'])].add(tuple(row['word']))
    return allowed


def relations(case,allow):
    chars,row=case['text'],case['row']
    ids=IDPool()
    clauses=CNF()
    obligations={}
    groups=defaultdict(list)
    for i,c in enumerate(chars):
        groups[c].append(i)
    pairs={}
    for g in groups.values():
        for i,j in itertools.combinations(g,2):
            pairs[i,j]=ids.id(('equal',i,j))
        for i,j,k in itertools.combinations(g,3):
            a,b,c=pairs[i,j],pairs[j,k],pairs[i,k]
            clauses.extend([[-a,-b,c],[-a,-c,b],[-b,-c,a]])
    for a,b in BASE['returns'](row):
        g=ids.id(('return',a,b))
        obligations[g]=dict(kind='return',start=a+3,stop=b+4)
        valid=[pairs[a,t] for t in range(a+1,b) if (a,t) in pairs]
        valid.extend(pairs[t,b] for t in range(a+1,b) if (t,b) in pairs)
        clauses.append([-g]+valid)
    for a,cipher in case['windows']:
        word=pattern(chars[a:a+6])
        choices=sorted(set(refinements(word))&allow[cipher])
        g=ids.id(('local',a))
        obligations[g]=dict(kind='local',start=a+3,stop=a+9,cipher=cipher)
        modes=[]
        for i,f in enumerate(choices):
            guard=ids.id(('choice',a,i))
            modes.append(guard)
            for x,y in itertools.combinations(range(6),2):
                if (a+x,a+y) in pairs:
                    eq=pairs[a+x,a+y]
                    clauses.append([-g,-guard,eq if f[x]==f[y] else -eq])
        clauses.append([-g,*modes])
    return clauses,obligations,pairs


def case_key(row):
    return tuple(row.get(name) for name in ('kind','panel','book','profile','offset'))


def run_single(case,allowed,expect):
    formula,obs,pairs=relations(case,allowed)
    all_flags=list(obs)
    out=dict(clauses=len(formula.clauses),variables=formula.nv,flags=len(all_flags))
    with Cadical195(bootstrap_with=formula.clauses) as solver:
        def submit(flags):
            solver.conf_budget(30000)
            return solver.solve_limited(assumptions=flags)
        result=submit(all_flags)
        out['sat']=result
        if expect:
            assert result is True
        if result is False:
            kept=sorted(solver.get_core())
            for bit in kept.copy():
                sub=[g for g in kept if g!=bit]
                rank=submit(sub)
                if rank is False:
                    kept=sub
            assert submit(kept) is False
            out['core']=[obs[g] for g in kept]
            checks=[]
            for bit in kept:
                unresolved=submit([g for g in kept if g!=bit])
                example=None
                if unresolved:
                    values=set(solver.get_model())
                    parent=list(range(len(case['row'])))
                    def find(a):
                        while a!=parent[a]:
                            a=parent[a]
                        return a
                    for (a,b),lit in pairs.items():
                        if lit in values:
                            parent[find(a)]=find(b)
                    example=pattern([find(t) for t in range(len(parent))])
                    assert all((example[a]==example[b])==(lit in values) for (a,b),lit in pairs.items())
                checks.append(dict(omitted=obs[bit],sat=unresolved,word=example))
            out['deletions']=checks
    return out


def main():
    source=(HERE/'result.json').read_bytes()
    broad=json.loads(source)
    placements,prior,ct,witness=prepare()
    assert broad['source_sha256']==prior and broad['corpus_sha256']==ct
    by_key={case_key(case):case for case in placements}
    allowed=lookup(broad['catalogue'])
    out=dict(corpus_sha256=ct,code_sha256=sha(Path(__file__).read_bytes()),inputs_sha256=sha(source),cases=[])
    scopes=[r for r in broad['cases'] if r['kind']=='control' or r['status']=='INFEASIBLE']
    for item in scopes:
        key=case_key(item)
        case=by_key[key]
        verdict=run_single(case,allowed,item['kind']=='control')
        verdict['key']=key
        out['cases'].append(verdict)
        print(key,verdict['sat'],verdict.get('core'),flush=True)
    (HERE/'core.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
