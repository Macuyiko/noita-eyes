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
        trace = {t:model.new_int_var(0,n,f'rank_{j}_{t}') for t in range(anchor+1,end+1)}
        after = {end:n}
        for s in range(end-1,anchor-1,-1):
            image = model.new_int_var(0,n,f'next_rank_{j}_{s}')
            aux = membership[-1][row[s+1]]
            model.add(image == after[s+1]).only_enforce_if(aux)
            model.add(image == trace[s+1]).only_enforce_if(aux.Not())
            after[s] = image
        head = root
        for t,rank in trace.items():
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
        for a,b in ties:
            model.add(trace[a] == trace[b])
        result.append({'name':name,'anchor':anchor,'ties':ties,'trace':trace})
    return result
