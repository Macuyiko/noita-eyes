import hashlib
import itertools
import json
import random
from pathlib import Path

from ortools.sat.python import cp_model


HERE = Path(__file__).resolve().parent
CORPUS = HERE.parents[1]/'data/corpus.json'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def decode(root,policy,row):
    deck = list(root)
    for label in row:
        head = deck.index(label)
        if head not in policy:
            return None
        anchor = policy[head]
        deck[head],deck[anchor] = deck[anchor],deck[head]
        deck = deck[-1:]+deck[:-1]
    return deck


def solve(stages,n,k,seconds,workers,log=None):
    model = cp_model.CpModel()

    def fresh(prefix):
        return [model.new_int_var(0,n-1,f'{prefix}_{i}') for i in range(n)]

    root = fresh('root')
    model.add_all_different(root)
    active = [model.new_bool_var(f'read_{i}') for i in range(n)]
    model.add(sum(active)<=k)
    for h in (1,2):
        model.add(active[h]==0)
    bit = [model.new_bool_var(f'anchor_{i}') for i in range(n)]
    frame = 0

    def advance(initial,row,tag,t0):
        deck = initial
        for j,card in enumerate(row):
            t = (t0+j)%n
            head = model.new_int_var(0,n-1,f'{tag}_head_{j}')
            model.add_element(head,[active[(x+t)%n] for x in range(n)],1)
            chosen = model.new_bool_var(f'{tag}_policy_{j}')
            model.add_element(head,[bit[(x+t)%n] for x in range(n)],chosen)
            model.add_element(head,deck,card)
            a0,a1 = (-t)%n,(1-t)%n
            displaced = model.new_int_var(0,n-1,f'{tag}_displaced_{j}')
            model.add(displaced==deck[a0]).only_enforce_if(~chosen)
            model.add(displaced==deck[a1]).only_enforce_if(chosen)
            out = fresh(f'{tag}_after_{j}')
            for h in range(n):
                if h==a1:
                    # The physical slot 1 can never be read.
                    model.add(out[h]==card).only_enforce_if(chosen)
                    model.add(out[h]==deck[h]).only_enforce_if(~chosen)
                    continue
                hit = model.new_bool_var(f'{tag}_hit_{j}_{h}')
                model.add(head==h).only_enforce_if(hit)
                model.add(head!=h).only_enforce_if(~hit)
                if h==a0:
                    model.add(out[h]==card).only_enforce_if(~chosen)
                    model.add(out[h]==displaced).only_enforce_if([chosen,hit])
                    model.add(out[h]==deck[h]).only_enforce_if([chosen,~hit])
                else:
                    model.add(out[h]==displaced).only_enforce_if(hit)
                    model.add(out[h]==deck[h]).only_enforce_if(~hit)
            deck = out
        return deck

    deck = root
    for i,(left,right) in enumerate(stages):
        a = advance(deck,left,f'l{i}',frame)
        if right is not None:
            assert len(left)==len(right)
            b = advance(deck,right,f'r{i}',frame)
            for x,y in zip(a,b):
                model.add(x==y)
        deck = a
        frame += len(left)

    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = seconds
    s.parameters.num_search_workers = workers
    s.parameters.random_seed = 1194
    if log:
        messages = []
        s.parameters.log_to_stdout = False
        s.parameters.log_search_progress = True
        s.log_callback = messages.append
    status = s.solve(model)
    if log:
        log.write_text('\n'.join(messages),encoding='utf-8')
    result = dict(status=s.status_name(status),seconds=s.wall_time,
                  branches=s.num_branches,conflicts=s.num_conflicts)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        initial = [s.value(x) for x in root]
        policy = {i:s.value(bit[i]) for i in range(n) if s.value(active[i])}
        deck0 = initial
        for left,right in stages:
            final = decode(deck0,policy,left)
            assert final is not None
            if right is not None:
                assert final==decode(deck0,policy,right)
            deck0 = final
        result.update(root=initial,policy=policy,joined=deck0)
    return result


def check_tiny():
    n,k=5,2
    keys = []
    for active in itertools.combinations([0,3,4],k):
        for bits in itertools.product((0,1),repeat=k):
            policy = dict(zip(active,bits))
            keys.extend((root,policy) for root in itertools.permutations(range(n)))
    rng = random.Random(1194)
    out = {'key_count':len(keys),'SAT':0,'UNSAT':0}
    for i in range(36):
        length = 1+i%4
        root,policy = rng.choice(keys)
        sequences = list(itertools.product(policy,repeat=length))
        a,b = (sequences[j] for j in rng.choices(range(len(sequences)),k=2))
        paths = []
        for seq in (a,b):
            deck = list(root)
            labels = []
            for h in seq:
                labels.append(deck[h])
                deck = decode(deck,policy,labels[-1:])
            paths.append(labels)
        if i%4==0:
            paths[1] = paths[0][:]
        actual = any((first:=decode(r,p,paths[0])) is not None and first==decode(r,p,paths[1])
                     for r,p in keys)
        test = solve([paths],n,k,2,1)
        assert test['status']==('OPTIMAL' if actual else 'INFEASIBLE'), test
        out['SAT' if actual else 'UNSAT'] += 1
    assert out['SAT'] and out['UNSAT']
    return out


def main():
    source = CORPUS.read_bytes()
    ct = json.loads(source)['full']
    assert sum(map(len,ct.values()))==1036
    result = dict(corpus_sha256=digest(source),code_sha256=digest(Path(__file__).read_bytes()),tiny=check_tiny(),cases=[])
    print('Tiny',result['tiny'],flush=True)
    cases = []
    groups = [('first_ew','E1','W1',25,29),('second_ew','E1','W1',33,37),
              ('first_ee','E4','E5',21,25),('second_ee','E4','E5',28,29)]
    for name,l,r,fork,end in groups:
        assert all(a!=b for a,b in zip(ct[l][fork:end],ct[r][fork:end]))
        assert all(a==b for a,b in zip(ct[l][end:end+3],ct[r][end:end+3]))
        for delay in range(4):
            stop = end+delay
            cases.append((f'{name}_{delay}',[(l,r,fork,stop)]))
    cases.append(('joint_ew',[('E1','W1',25,29),('E1',None,29,33),('E1','W1',33,37)]))
    for name,coords in cases:
        stages = [(ct[l][i:j],None if r is None else ct[r][i:j]) for l,r,i,j in coords]
        log = HERE/(name+'.log')
        record = solve(stages,83,37,12,16,log)
        record.update(case=name,coordinates=coords,log_sha256=digest(log.read_bytes()))
        if 'joined' in record:
            left,right,_,exit_at = coords[-1]
            literal = []
            for a,b in zip(ct[left][exit_at:],ct[right][exit_at:]):
                if a!=b:
                    break
                literal.append(a)
            count = 0
            deck = record['joined']
            for card in literal:
                after = decode(deck,record['policy'],[card])
                if after is None:
                    break
                count += 1
                deck = after
            record.update(common_available=len(literal),common_replayed=count)
        result['cases'].append(record)
        latest = HERE/'result.json'
        stage = latest.with_suffix('.tmp')
        stage.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
        stage.replace(latest)
        print(name,record['status'],record['seconds'],record.get('common_replayed'),flush=True)


if __name__=='__main__':
    main()
