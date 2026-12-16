def add_history(model,values,membership,panels,n,specs,equality=None):
    equality = {} if equality is None else equality
    def same(a,b):
        if a == b:
            return 1
        pair = tuple(sorted((a,b)))
        if pair not in equality:
            flag = model.new_bool_var(f'rank_equal_{pair[0]}_{pair[1]}')
            model.add(values[a] == values[b]).only_enforce_if(flag)
            model.add(values[a] != values[b]).only_enforce_if(flag.Not())
            equality[pair] = flag
        return equality[pair]
    result = []
    for j,(name,anchor,ties) in enumerate(specs):
        row = panels[name]
        end = max(max(pair) for pair in ties)
        root = values[row[anchor]]
        model.add(root < n)
        parent = {t:t for t in range(anchor+1,end+1)}
        def representative(t):
            while parent[t] != t:
                t = parent[t]
            return t
        for a,b in ties:
            a,b = representative(a),representative(b)
            parent[max(a,b)] = min(a,b)
        rank_variables = {r:model.new_int_var(0,n,f'rank_{j}_{r}')
                          for r in sorted({representative(t) for t in parent})}
        trace = {t:rank_variables[representative(t)] for t in parent}
        after = {end:n}
        for s in range(end-1,anchor-1,-1):
            image = model.new_int_var(0,n,f'next_rank_{j}_{s}')
            aux = membership[-1][row[s+1]]
            model.add(image == after[s+1]).only_enforce_if(aux)
            model.add(image == trace[s+1]).only_enforce_if(aux.Not())
            after[s] = image
        head = root
        before = {}
        for t,rank in trace.items():
            before[t] = head
            selected = values[row[t]]
            aux = membership[-1][row[t]]
            model.add(selected != head)
            next_head = model.new_int_var(0,n-1,f'head_{j}_{t}')
            model.add(next_head == head).only_enforce_if(aux)
            model.add(next_head == selected).only_enforce_if(aux.Not())
            head = next_head
            last = model.new_int_var(0,t-anchor,f'last_{j}_{t}')
            model.add_max_equality(last,[0]+[(s-anchor+1)*same(row[s],row[t]) for s in range(anchor,t)])
            seen = model.new_bool_var(f'seen_{j}_{t}')
            model.add(last >= 1).only_enforce_if(seen)
            model.add(last == 0).only_enforce_if(seen.Not())
            previous = model.new_int_var(0,n,f'previous_rank_{j}_{t}')
            model.add_element(last,[0]+[after[s] for s in range(anchor,t)],previous)
            model.add(rank == previous).only_enforce_if([aux.Not(),seen])
            model.add(rank == selected).only_enforce_if([aux.Not(),seen.Not()])
            model.add(rank == n).only_enforce_if(aux)
            model.add(rank < n).only_enforce_if(aux.Not())
        rank_equality = {}
        def same_rank(s,t):
            a,b = sorted((representative(s),representative(t)))
            if a == b:
                return 1
            if (a,b) not in rank_equality:
                flag = model.new_bool_var(f'rank_pair_{j}_{a}_{b}')
                model.add(trace[a] == trace[b]).only_enforce_if(flag)
                model.add(trace[a] != trace[b]).only_enforce_if(flag.Not())
                rank_equality[a,b] = flag
            return rank_equality[a,b]
        for t,rank in trace.items():
            aux = membership[-1][row[t]]
            last_slot = model.new_int_var(0,t-anchor-1,f'last_slot_{j}_{t}')
            model.add_max_equality(last_slot,[0]+[(s-anchor)*same_rank(s,t) for s in range(anchor+1,t)])
            reused = model.new_bool_var(f'reused_slot_{j}_{t}')
            model.add(last_slot >= 1).only_enforce_if(reused)
            model.add(last_slot == 0).only_enforce_if(reused.Not())
            old_head = model.new_int_var(0,n-1,f'old_head_{j}_{t}')
            model.add_element(last_slot,[0]+[before[s] for s in range(anchor+1,t)],old_head)
            model.add(values[row[t]] == old_head).only_enforce_if([aux.Not(),reused])
            model.add(values[row[t]] == rank).only_enforce_if([aux.Not(),reused.Not()])
        for a,b in ties:
            model.add(trace[a] == trace[b])
        result.append({'name':name,'anchor':anchor,'ties':ties,'trace':trace})
    return result
