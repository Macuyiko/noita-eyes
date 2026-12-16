"""Reflection-trigger wheel and exact two-block projection on the E3 space bank."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import random

import numpy as np
from ortools.sat.python import cp_model
from crib_exchange_residence import propagate, residence_chart, QUOTE, kernel


def check(txt, row, triggers):
    states, _, segments, _ = propagate(txt, row, 42, 83)
    obs, life, alphabet, _ = residence_chart(txt, row, states, segments, 1)
    nodes = sorted({u for u, _, _ in obs})
    heads = sorted({h for _, h, _ in obs})
    groups = [[nodes.index(u) for u in nodes if t in life[u]] for t in range(len(states))]
    groups.append([len(nodes) + j for j in range(len(heads))])
    first_step = len(nodes) + len(heads)
    width = first_step + len(alphabet)
    parity = cp_model.CpModel()
    bits = [parity.new_bool_var(str(i)) for i in range(width)]
    equations = np.zeros((len(obs),width),dtype=int)
    for r,(u, h, v) in enumerate(obs):
        indices = [nodes.index(u), len(nodes) + heads.index(h)] + [first_step+i for i,k in enumerate(v) if k%2]
        equations[r,nodes.index(u)] = 1
        equations[r,len(nodes)+heads.index(h)] = -1
        equations[r,first_step:] = v
        parity.add_bool_xor([bits[indices[0]].Not()] + [bits[i] for i in indices[1:]])
    for g in groups:
        parity.add_linear_constraint(sum(bits[i] for i in g), len(g)-21, 21)
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 20
    solver.parameters.num_search_workers = 8
    status = solver.status_name(solver.solve(parity))
    basis = kernel(equations,2)
    final_classes = {}
    for prime in (2,3,7):
        projected = kernel(equations,prime)
        bins = defaultdict(list)
        for i in groups[-2]:
            bins[tuple(projected[i])].append(nodes[i][1])
        final_classes[prime] = sorted(bins.values(),key=len,reverse=True)
    forced = []
    for group_index,g in enumerate(groups):
        counts = defaultdict(list)
        for i in g:
            counts[tuple(basis[i])].append(i)
        for same in counts.values():
            if len(same)>21:
                forced.append(dict(group=group_index, labels=[nodes[i] if i<len(nodes) else heads[i-len(nodes)] for i in same]))
    checks = {}
    for trigger in triggers:
        sign = 1
        coef = np.zeros(len(alphabet), dtype=int)
        history = [(sign,coef.copy())]
        for char in txt:
            if char == ' ':
                continue
            if char == trigger:
                sign = -sign
                coef = -coef
            coef[alphabet.index(char)] += 1
            history.append((sign,coef.copy()))
        mat = np.zeros((len(obs), width), dtype=int)
        for j,(u,h,v) in enumerate(obs):
            sign,coef = history[int(v.sum())]
            mat[j,nodes.index(u)] = sign
            mat[j,len(nodes)+heads.index(h)] = -1
            mat[j,first_step:] = coef
        bases = {p: kernel(mat,p) for p in (2,3,7)}
        bad = None
        for mod in (42,21,14,7,6,3,2):
            for gi,g in enumerate(groups):
                bins = defaultdict(list)
                for i in g:
                    sig = tuple(tuple(b[i]) for p,b in bases.items() if mod%p == 0)
                    bins[sig].append(i)
                for occupants in bins.values():
                    if len(occupants)>42//mod:
                        labels = [nodes[i] if i<len(nodes) else heads[i-len(nodes)] for i in occupants]
                        bad = dict(modulus=mod, segment=gi if gi<len(states) else 'heads', occupants=labels)
                        break
                if bad: break
            if bad: break
        checks[trigger] = bad
    return dict(parity=status,final_classes=final_classes,forced=forced,parity_dimension=basis.shape[1],triggers=checks)


def main():
    here = Path(__file__).resolve().parent
    corpus = here.parent/'data/corpus.json'
    rows = json.loads(corpus.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    row = rows['E3']
    txt = QUOTE.replace('\n',' ').replace('us the reveal','us to reveal')[6:6+len(row)]
    alphabet = sorted(set(txt)-{' '})
    rng = random.Random(1629)
    plants = []
    for trigger in alphabet:
        heads = dict(zip(sorted(set(txt)),rng.sample(range(83),len(set(txt)))))
        h = heads[' ']
        if h>=42:
            heads = {a: (0 if x==h else h if x==0 else x) for a,x in heads.items()}
        h,q = heads[' '],rng.randrange(42,83)
        moves = {}
        for a in alphabet:
            d = rng.randrange(42)
            moves[a] = [((d-x) if a==trigger else (x-d))%42 for x in range(42)] + rng.sample(range(42,83),41)
        root = rng.sample(range(83),83)
        deck,ct = root.copy(),[]
        for a in txt:
            ct.append(deck[heads[a]])
            if a==' ': deck[h],deck[q]=deck[q],deck[h]
            else: deck=[deck[x] for x in moves[a]]
        result = check(txt,ct,[trigger])
        assert result['parity'] in ('FEASIBLE','OPTIMAL') and not result['triggers'][trigger]
        plants.append(hashlib.sha256(json.dumps([root,heads,q,moves]).encode()).hexdigest())
    result=check(txt,row,alphabet)
    print(result['parity'],[a for a,x in result['triggers'].items() if x is None])
    files=[corpus,Path(__file__),here/'crib_exchange_residence.py',here/'crib_exchange_wheels.py',here/'naugam_transcribing_scan.py']
    here.joinpath('crib_reflection_exception.json').write_text(json.dumps(dict(result=result,controls=plants,
        coordinates='E3 raw[0:137) edited offset6; previously examined',hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files})))

if __name__=='__main__':main()


