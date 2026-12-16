"""Necessary class inequalities imposed by a constant relative deck chart on an interval."""
import hashlib
import itertools
import json
import random
from pathlib import Path

from pysat.solvers import Solver
from refrain_isomorph import ROOT, NAMES, repeats


def constraints(words,ct):
    forbidden=set()
    for a,ca in enumerate(ct):
        wa=words[a]
        for i,end in repeats(ca):
            j=end-1
            for b,cb in enumerate(ct):
                wb=words[b]
                for u in range(len(cb)-(j-i)):
                    v=u+j-i
                    first=wa[i]==wb[u]
                    last=wa[j]==wb[v]
                    # Relative chart sends ca[i] to cb[u] iff heads agree.
                    if not ((first!=last and cb[u]==cb[v]) or
                            (first and last and cb[u]!=cb[v])):
                        continue
                    pairs=frozenset(tuple(sorted((x,y))) for x,y in zip(wa[i:j],wb[u:v]) if x!=y)
                    forbidden.add(pairs)
    minimal=[]
    for clause in sorted(forbidden,key=lambda x:(len(x),sorted(x))):
        if not any(smaller<=clause for smaller in minimal):
            minimal.append(clause)
    return minimal


def binary(alphabet,clauses):
    ids={a:i+1 for i,a in enumerate(alphabet)}
    with Solver(name='g4') as s:
        s.add_clause([-1])
        pairs={}
        for clause in clauses:
            for x,y in sorted(clause):
                if (x,y) in pairs:
                    continue
                p=len(ids)+len(pairs)+1
                a,b=ids[x],ids[y]
                pairs[x,y]=p
                for rule in [[-p,a,b],[-p,-a,-b],[p,-a,b],[p,a,-b]]:
                    s.add_clause(rule)
            s.add_clause([pairs[k] for k in sorted(clause)])
        if not s.solve():
            return None
        model=set(s.get_model())
        return ''.join(a for a,i in ids.items() if i in model)


def least_binary(alphabet,clauses):
    from pysat.card import CardEnc
    ids={a:i+1 for i,a in enumerate(alphabet)}
    pairs=sorted(set().union(*clauses))
    flags={pair:len(ids)+i+1 for i,pair in enumerate(pairs)}
    cnf=[[flags[k] for k in clause] for clause in clauses]
    for (x,y),p in flags.items():
        a,b=ids[x],ids[y]
        cnf.extend([[-p,a,b],[-p,-a,-b]])
    for bound in range(len(ids)//2+1):
        extra=CardEnc.atmost(list(ids.values()),bound=bound,top_id=len(ids)+len(flags))
        with Solver(name='g4',bootstrap_with=cnf+extra.clauses) as solver:
            if solver.solve():
                model=set(solver.get_model())
                return ''.join(c for c,i in ids.items() if i in model)
    return None


def ternary(alphabet,clauses):
    ids={a:tuple(range(1+3*i,4+3*i)) for i,a in enumerate(alphabet)}
    with Solver(name='g4') as s:
        for group in ids.values():
            s.add_clause(list(group))
            for a,b in itertools.combinations(group,2):
                s.add_clause([-a,-b])
        flags={}
        for clause in clauses:
            for x,y in sorted(clause):
                if (x,y) not in flags:
                    p=3*len(ids)+len(flags)+1
                    flags[x,y]=p
                    for a,b in zip(ids[x],ids[y]):
                        s.add_clause([-p,-a,-b])
            s.add_clause([flags[k] for k in sorted(clause)])
        if s.solve():
            model=set(s.get_model())
            return [''.join(c for c,row in ids.items() if row[i] in model) for i in range(3)]
    return None


def screen(words,ct):
    alphabet=sorted(set(''.join(words)))
    clauses=constraints(words,ct)
    def valid(group):
        return all(any((a in group)!=(b in group) for a,b in clause) for clause in clauses)
    free=binary(alphabet,clauses)
    assert free is None or valid(free)
    least=least_binary(alphabet,clauses) if free is not None else None
    assert (least is None)==(free is None) and (least is None or valid(least))
    three=ternary(alphabet,clauses) if free is None else None
    if three is not None:
        assert all(any(any((x in g)!=(y in g) for g in three) for x,y in clause) for clause in clauses)
    return dict(least_binary=least,ternary_if_needed=three,clause_count=len(clauses),one=not clauses,
                singleton=''.join(c for c in alphabet if valid(c)),binary=free)


def main():
    cp=ROOT/'data/corpus.json'
    receipt=ROOT/'experiments/refrain_isomorph.json'
    full=json.loads(cp.read_text())['full']
    assert sum(map(len,full.values()))==1036
    ct=[full[n][1:] for n in NAMES]
    alt=[r[:49]+r[49+k:]+r[49:49+k] for r,k in zip(ct,(7,11,13))]
    inputs=[cp,receipt,Path(__file__).resolve(),Path(__file__).with_name('refrain_isomorph.py').resolve()]
    previous=json.loads(receipt.read_text())['results']
    results={}
    rng=random.Random(1401)
    # Test exact clauses and XOR encoding against exhaustive tiny partitions.
    for _ in range(30):
        words=[''.join(rng.choices('abcde',k=25)) for _ in range(3)]
        rows=[rng.choices(range(11),k=25) for _ in words]
        clauses=constraints(words,rows)
        expected=any(all(any((x in g)!=(y in g) for x,y in r) for r in clauses)
                     for n in range(6) for g in itertools.combinations('abcde',n))
        assert expected==(binary('abcde',clauses) is not None)
        brute3=any(all(any(colors[ord(x)-97]!=colors[ord(y)-97] for x,y in r) for r in clauses)
                  for colors in itertools.product(range(3),repeat=5))
        assert brute3==(ternary('abcde',clauses) is not None)
    for mode,prior in previous.items():
        path=ROOT/'experiments/lumikki_rank_source'/(mode+'.normalized.txt')
        inputs.append(path)
        text=path.read_text(encoding='utf8')
        controls=[]
        for loc in prior['plants']:
            words=[text[i:i+len(c)] for i,c in zip(loc,ct)]
            chars=sorted(set(''.join(words)))
            special=rng.choice(chars)
            perms=[rng.sample(range(83),83) for _ in range(2)]
            encrypted=[]
            for word in words:
                row=[]
                deck=rng.sample(range(83),83)
                for c in word:
                    row.append(deck[chars.index(c)])
                    deck=[deck[i] for i in perms[c==special]]
                encrypted.append(row)
            rec=screen(words,encrypted)
            assert special in rec['singleton'] and rec['binary'] is not None
            controls.append(special)
        results[mode]={'plant_specials':controls}
        for name,cts in [('target',ct),('tail_control',alt)]:
            rows=[]
            for opening,triples in prior[name]['survivors'].items():
                for loc in triples:
                    words=[text[i:i+len(c)] for i,c in zip(loc,cts)]
                    rows.append(dict(opening=opening,starts=loc,**screen(words,cts)))
            print(mode,name,len(rows),sum(r['one'] for r in rows),sum(bool(r['singleton']) for r in rows),
                  sum(' ' in r['singleton'] for r in rows),sum(r['binary'] is not None for r in rows),flush=True)
            results[mode][name]=rows
    out=dict(coords='source offsets zero-based; full bodies raw[1:end)',seed=1401,
             hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs},results=results)
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))


if __name__=='__main__':
    main()
