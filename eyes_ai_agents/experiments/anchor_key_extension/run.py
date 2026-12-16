import hashlib
import json
import math
import random
import sys
from pathlib import Path
from time import monotonic

import numpy as np
from numba import njit, prange, set_num_threads


HERE = Path(__file__).resolve().parent
BASE = HERE.parent / 'anchor_opening'
sys.path.insert(0, str(BASE))
from run import CORPUS, plant, solve  # resolved from the frozen experiment via main below


def sha(data):
    return hashlib.sha256(data).hexdigest()


@njit(cache=True)
def losses(rows, root, policy, n_previous):
    counts = np.zeros(83, np.int32)
    origin = np.empty(83, np.int32)
    for h in range(83):
        origin[root[h]] = h
    for row in rows:
        location = origin.copy()
        deck = root.copy()
        for t,c in enumerate(row):
            x = location[c]
            h = x+t
            if h >= 83:
                h -= 83
            counts[h] += 3 if t < n_previous else 1
            anchor = policy[h]-t
            if anchor < 0:
                anchor += 83
            other = deck[anchor]
            location[other] = x
            location[c] = anchor
            deck[x] = other
            deck[anchor] = c
    blocked = counts[1]+counts[2]
    counts[1] = counts[2] = 0
    used = 0
    anchor_zero = False
    anchor_one = False
    concentration = 0
    for h in range(83):
        if counts[h]:
            used += 1
            anchor_zero |= policy[h] == 0
            anchor_one |= policy[h] == 1
            concentration += counts[h]*counts[h]
    overflow = 0
    if used > 37:
        ordered = np.sort(counts)
        for i in range(46):
            overflow += ordered[i]
    penalty = int(not (anchor_zero and anchor_one))
    return blocked+overflow+penalty, concentration


@njit(cache=True)
def search(rows, initial_root, initial_policy, previous, proposals, seed):
    np.random.seed(seed)
    root,policy = initial_root.copy(),initial_policy.copy()
    loss, conc = losses(rows,root,policy,previous)
    best_loss = loss
    best_root,best_policy = root.copy(),policy.copy()
    best_conc = conc
    smooth = 0.1 / (9 * rows.shape[1] * 3)**2
    for i in range(proposals):
        temperature = 2.4 * math.exp(-5.0 * ((i % 40000) / 40000.0))
        swap = np.random.random() < 0.78
        x = np.random.randint(83)
        y = np.random.randint(82)
        if y >= x:
            y += 1
        if swap:
            root[x],root[y] = root[y],root[x]
        else:
            policy[x] ^= 1
        new_loss, new_conc = losses(rows,root,policy,previous)
        delta = new_loss-loss - smooth*(new_conc-conc)
        if delta <= 0 or np.random.random() < math.exp(-delta/temperature):
            loss,conc = new_loss,new_conc
            if (loss < best_loss) or (loss == best_loss and conc > best_conc):
                best_root,best_policy = root.copy(),policy.copy()
                best_loss,best_conc = loss,conc
                if loss == 0:
                    return best_loss,best_conc,best_root,best_policy,i+1
        elif swap:
            root[x],root[y] = root[y],root[x]
        else:
            policy[x] ^= 1
        if (i+1)%40000 == 0:
            root,policy = best_root.copy(),best_policy.copy()
            loss,conc = best_loss,best_conc
    return best_loss,best_conc,best_root,best_policy,proposals


@njit(parallel=True,cache=True)
def batch(rows,root,policy,previous,proposals,seed):
    values = np.empty((12,3),np.int64)
    roots = np.empty((12,83),np.int32)
    policies = np.empty((12,83),np.int32)
    for i in prange(12):
        cost,conc,root_i,policy_i,count = search(rows,root,policy,previous,proposals,seed+i)
        values[i,0],values[i,1],values[i,2] = cost,conc,count
        roots[i],policies[i] = root_i,policy_i
    return values,roots,policies


def replay(rows, root, policy, previous):
    counts = [0]*83
    for row in rows:
        deck = list(root)
        for t, card in enumerate(row):
            head = deck.index(card)
            counts[head] += 3 if t < previous else 1
            anchor = policy[head]
            deck[head],deck[anchor] = deck[anchor],deck[head]
            deck = deck[-1:]+deck[:-1]
    heads = sorted((h for h,n in enumerate(counts) if n and h not in (1,2)),
                   key=lambda h:(-counts[h],h))
    cost = counts[1]+counts[2]+sum(counts[h] for h in heads[37:])
    cost += int({policy[h] for h in heads} != {0,1})
    return cost,tuple(heads[:37])


def extend_key(rows, root, policy, heads):
    stops = []
    for row in rows:
        deck = list(root)
        for t,card in enumerate(row,1):
            head = deck.index(card)
            if head not in heads:
                stops.append(t)
                break
            anchor = policy[head]
            deck[head],deck[anchor] = deck[anchor],deck[head]
            deck = deck[-1:]+deck[:-1]
        else:
            stops.append(None)
    return stops


def main():
    set_num_threads(6)
    ct = CORPUS.read_bytes()
    full = json.loads(ct)
    rows = [full['full'][name][1:] for name in full['names']]
    assert sum(map(len,rows))==1027
    previous = (BASE/'result.json').read_bytes()
    ext = (BASE/'extension.json').read_bytes()
    assert json.loads(previous)['code_sha256']==sha((BASE/'run.py').read_bytes())
    source = json.loads(ext)
    seed = source['seed']
    known, root_hash, policy_hash = plant([row[:64] for row in rows],83,37,(0,1),seed)
    assert root_hash==source['plant_root_sha256'] and policy_hash==source['plant_policy_sha256']
    rng = random.Random(seed)
    planted_root = rng.sample(range(83),83)
    planted_heads = rng.sample(sorted(set(range(83))-{1,2}),37)
    planted_policy = [0]*83
    for index,h in enumerate(planted_heads):
        planted_policy[h] = index%2
    assert sha(bytes(planted_root))==root_hash
    assert sha(json.dumps({h:planted_policy[h] for h in planted_heads},sort_keys=True).encode())==policy_hash
    assert replay([row[:42] for row in known],planted_root,planted_policy,26)[0]==0

    fixed = dict(code_sha256=sha(Path(__file__).read_bytes()),corpus_sha256=sha(ct),
                 prior_result_sha256=sha(previous),prior_extension_sha256=sha(ext),
                 known_root=planted_root,known_policy={h:planted_policy[h] for h in planted_heads},
                 cases=[])

    def save():
        output=HERE/'result.json'
        stage=output.with_suffix('.tmp')
        stage.write_text(json.dumps(fixed,indent=2)+'\n',encoding='utf-8')
        stage.replace(output)

    blind = solve([row[:26] for row in known],83,37,(0,1),25,16,HERE/'seed.log')
    fixed['seed_case'] = blind
    save()
    print('Seed',blind['status'],blind['seconds'],flush=True)
    if blind['status'] not in ('OPTIMAL','FEASIBLE'):
        return
    eye = next(c for c in json.loads(previous)['cases'] if c['case']=='eyes_1_2_26')
    depth_passed = 26
    for kind,dataset,initial in [('plant',known,blind),('eyes',rows,eye)]:
        root = np.array(initial['root'],np.int32)
        policy = np.zeros(83,np.int32)
        for h,a in initial['policy'].items():
            policy[int(h)] = a
        assert replay([row[:26] for row in dataset],root,policy,26)[0]==0
        last = 26
        for depth in (30,36,42):
            if kind=='eyes' and depth>depth_passed:
                break
            prefix = np.array([row[:depth] for row in dataset],np.int32)
            baseline = replay(prefix,root,policy,last)[0]
            assert losses(prefix,root,policy,last)[0]==baseline
            start = monotonic()
            values,roots,policies = batch(prefix,root,policy,last,160000,94192+depth*12)
            codes = [(int(v[0]),-int(v[1]),i) for i,v in enumerate(values)]
            i = min(codes)[2]
            starts = []
            for j,(cost,conc,count) in enumerate(values):
                actual,heads = replay(prefix,roots[j],policies[j],last)
                assert actual==cost and (cost or len(heads)<=37)
                starts.append(dict(loss=int(cost),concentration=int(conc),proposals=int(count),
                                   root=roots[j].tolist(),policy=policies[j].tolist()))
            final = int(values[i,0])
            report = dict(kind=kind,depth=depth,previous=last,baseline=baseline,best=final,
                          selected=i,wall=monotonic()-start,restarts=starts)
            fixed['cases'].append(report)
            print(kind,depth,baseline,final,sum(values[:,2]),report['wall'],flush=True)
            if final:
                save()
                break
            root,policy = roots[i],policies[i]
            _,heads = replay(prefix,root,policy,last)
            report['first_unreadable_raw'] = extend_key(dataset,root,policy,heads)
            save()
            last = depth
            if kind=='plant':
                depth_passed = depth


if __name__=='__main__':
    main()
