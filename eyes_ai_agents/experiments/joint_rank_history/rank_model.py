def add_history(model,values,membership,panels,n,specs):
    result = []
    for j,(name,anchor,ties) in enumerate(specs):
        row = panels[name]
        root = values[row[anchor]]
        model.add(root < n)
        head = root
        transport = list(range(n))
        trace = {}
        for t in range(anchor+1,max(max(pair) for pair in ties)+1):
            symbol = row[t]
            selected = values[symbol]
            aux = membership[-1][symbol]
            carrier = model.new_int_var(0,n,f'rank_{j}_{t}')
            model.add_element(selected,transport+[n],carrier)
            model.add(selected != head)
            after = []
            for b in range(n):
                is_head = model.new_bool_var(f'head_{j}_{t}_{b}')
                model.add(head == b).only_enforce_if(is_head)
                model.add(head != b).only_enforce_if(is_head.Not())
                is_selected = membership[b][symbol]
                value = model.new_int_var(0,n-1,f'carrier_{j}_{t}_{b}')
                model.add(value == root).only_enforce_if(is_selected)
                model.add(value == carrier).only_enforce_if([is_head,aux.Not()])
                model.add(value == transport[b]).only_enforce_if([is_head.Not(),is_selected.Not()])
                model.add(value == transport[b]).only_enforce_if(aux)
                after.append(value)
            next_head = model.new_int_var(0,n-1,f'head_{j}_{t}')
            model.add(next_head == selected).only_enforce_if(aux.Not())
            model.add(next_head == head).only_enforce_if(aux)
            transport,head = after,next_head
            trace[t] = carrier
        for a,b in ties:
            model.add(trace[a] == trace[b])
        result.append({'name':name,'anchor':anchor,'ties':ties,'trace':trace})
    return result
