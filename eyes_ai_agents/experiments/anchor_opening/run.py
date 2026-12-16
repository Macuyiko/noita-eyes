import hashlib
import itertools
import json
import random
from pathlib import Path

from ortools.sat.python import cp_model


HERE = Path(__file__).resolve().parent
CORPUS = HERE.parents[1] / 'data/corpus.json'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def show(deck, head, anchor):
    card = deck[head]
    after = list(deck)
    after[head], after[anchor] = after[anchor], after[head]
    return card, after[-1:] + after[:-1]


def replay(rows, root, policy):
    for row in rows:
        deck = root
        for card in row:
            head = deck.index(card)
            if head not in policy:
                return False
            seen, deck = show(deck, head, policy[head])
            assert seen == card
    return True


def plant(rows, n, k, anchors, seed):
    rng = random.Random(seed)
    root = rng.sample(range(n), n)
    readable = rng.sample(sorted(set(range(n)) - {(a+1)%n for a in anchors}), k)
    policy = {h: anchors[i % len(anchors)] for i,h in enumerate(readable)}
    tree = {(): ((), root)}
    used = {}
    for row in rows:
        for step, value in enumerate(row):
            parent, child = tuple(row[:step]), tuple(row[:step+1])
            if child in tree:
                continue
            out, deck = tree[parent]
            past = used.setdefault(parent, set())
            head = rng.choice([h for h in readable if h not in past])
            past.add(head)
            card, after = show(deck, head, policy[head])
            tree[child] = out+(card,), after
    output = [tree[tuple(row)][0] for row in rows]
    assert replay(output, root, policy)
    return output, digest(bytes(root)), digest(json.dumps(policy, sort_keys=True).encode())


def solve(rows, n, k, anchors, seconds, workers, log_path=None):
    model = cp_model.CpModel()
    nodes = {}
    for row in rows:
        for t in range(len(row)):
            nodes.setdefault(tuple(row[:t]), set()).update(row[t:])

    # In the co-rotating frame a step is a transposition with no extra shift.
    def slot(name):
        return model.new_int_var(0, n-1, name)

    positions = {prefix:{c:slot(f'p{j}_{c}') for c in sorted(cards)}
                 for j,(prefix,cards) in enumerate(nodes.items())}
    roots = positions[()]
    model.add_all_different(list(roots.values()))
    active = [model.new_bool_var(f'r{h}') for h in range(n)]
    model.add(sum(active) <= k)
    anchor_ids = [model.new_int_var(0,len(anchors)-1,f'a{h}') for h in range(n)]
    for h in range(n):
        for idx,anchor in enumerate(anchors):
            model.add(anchor_ids[h] != idx).only_enforce_if([active[h],active[(anchor+1)%n]])

    edges = dict.fromkeys(tuple(row[:t]) for row in rows for t in range(1,len(row)+1))
    for j,edge in enumerate(edges):
        prefix, card = edge[:-1], edge[-1]
        state = positions[prefix]
        shift = len(prefix)%n
        head = state[card]
        physical = slot(f'h{j}') if shift else head
        if shift:
            wrap = model.new_bool_var(f'w{j}')
            model.add(physical == head+shift-n*wrap)
        model.add_element(physical, active, 1)
        if edge not in positions:
            continue
        chosen = model.new_int_var(0,len(anchors)-1,f'x{j}')
        model.add_element(physical, anchor_ids, chosen)
        pivot = slot(f'v{j}')
        model.add_element(chosen, [(a-shift)%n for a in anchors], pivot)
        for later, next_pos in positions[edge].items():
            if later == card:
                model.add(next_pos == pivot)
            else:
                hit = model.new_bool_var(f't{j}_{later}')
                model.add(state[later] == pivot).only_enforce_if(hit)
                model.add(state[later] != pivot).only_enforce_if(~hit)
                model.add(next_pos == head).only_enforce_if(hit)
                model.add(next_pos == state[later]).only_enforce_if(~hit)

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = seconds
    solver.parameters.num_search_workers = workers
    solver.parameters.random_seed = 1192
    if log_path:
        lines = []
        solver.parameters.log_search_progress = True
        solver.parameters.log_to_stdout = False
        solver.log_callback = lines.append
    status = solver.solve(model)
    if log_path:
        log_path.write_text('\n'.join(lines), encoding='utf-8')
    result = dict(status=solver.status_name(status), seconds=solver.wall_time,
                  branches=solver.num_branches, conflicts=solver.num_conflicts,
                  nodes=len(nodes), edges=len(edges))
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        root = [None]*n
        for card,var in roots.items():
            root[solver.value(var)] = card
        spare = iter(sorted(set(range(n))-roots.keys()))
        root = [next(spare) if card is None else card for card in root]
        policy = {h:anchors[solver.value(anchor_ids[h])] for h in range(n) if solver.value(active[h])}
        assert len(policy)<=k and all((a+1)%n not in policy for a in policy.values())
        assert replay(rows,root,policy)
        result.update(root=root,policy=policy)
    return result


def tiny_check():
    n,k,anchors = 5,2,(0,1)
    alternatives = []
    for reads in itertools.combinations(range(n),k):
        for pivots in itertools.product(anchors,repeat=k):
            if any((a+1)%n in reads for a in pivots):
                continue
            policy = dict(zip(reads,pivots))
            alternatives.extend((root,policy) for root in itertools.permutations(range(n)))
    rng = random.Random(1192)
    cases = []
    for trial in range(48):
        root,policy = rng.choice(alternatives)
        rows = []
        for initial in policy:
            out,deck = [],root
            for head in [initial]+rng.choices(list(policy),k=5):
                card,deck = show(deck,head,policy[head])
                out.append(card)
            rows.append(out)
        if trial%2:
            # Preserve within-panel equality and no doubles while changing shared-card identities.
            names = rng.sample(range(n),n)
            rows[1] = [names[c] for c in rows[1]]
        possible = any(replay(rows,r,p) for r,p in alternatives)
        result = solve(rows,n,k,anchors,2,1)
        assert result['status'] == ('OPTIMAL' if possible else 'INFEASIBLE'), result
        cases.append(possible)
    assert 0 < sum(cases) < len(cases)
    return {'policies_and_roots':len(alternatives),'cases':len(cases),'compatible':sum(cases),
            'incompatible':len(cases)-sum(cases)}


def main():
    data = CORPUS.read_bytes()
    payload = json.loads(data)
    panels = [payload['full'][name] for name in payload['names']]
    assert sum(map(len,panels))==1036
    receipt = dict(corpus_sha256=digest(data),code_sha256=digest(Path(__file__).read_bytes()),
                   tiny=tiny_check(),cases=[])
    print('Tiny oracle',receipt['tiny'],flush=True)
    for raw in (0,1):
        for anchors in ((0,1),(0,1,2)):
            rows = [row[raw:raw+26] for row in panels]
            synthetic, root_hash, policy_hash = plant(rows,83,37,anchors,48219+10*raw+len(anchors))
            for depth, seconds in ((3,8),(12,15),(26,25)):
                for kind, suite in [('plant',synthetic),('eyes',rows)]:
                    name = f'{kind}_{raw}_{len(anchors)}_{depth}'
                    values = [row[:depth] for row in suite]
                    result = solve(values,83,37,anchors,seconds,16,HERE/(name+'.log'))
                    result.update(case=name,raw=raw,anchors=anchors,depth=depth,budget=seconds,
                                  prefix_sha256=digest(json.dumps(values).encode()))
                    if kind=='plant':
                        result.update(plant_root_sha256=root_hash,plant_policy_sha256=policy_hash)
                    receipt['cases'].append(result)
                    target = HERE/'result.json'
                    tmp = target.with_suffix('.tmp')
                    tmp.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
                    tmp.replace(target)
                    print(name,result['status'],result['seconds'],result['branches'],flush=True)
                    if result['status'] not in ('OPTIMAL','FEASIBLE'):
                        break
                if result['status'] not in ('OPTIMAL','FEASIBLE'):
                    break


if __name__ == '__main__':
    main()
