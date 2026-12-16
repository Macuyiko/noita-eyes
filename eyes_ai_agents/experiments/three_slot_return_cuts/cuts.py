import itertools


def strengthen(body, top, cnf, kind, arcs, attachments):
    named = len(attachments)
    count = {"lag_two": 0, "short_repeat": 0}
    next_var = top

    def some(alternatives):
        nonlocal next_var
        flags = []
        for terms in alternatives:
            next_var += 1
            flags.append(next_var)
            cnf.extend([-next_var, x] for x in terms)
        cnf.append(flags)

    for i in range(len(body) - 2):
        forms = []
        for parent in range(named):
            head, tail = 2 * parent + 1, 2 * parent + 2
            h = arcs[i].get((i + 1, head))
            t = arcs[i + 1].get((i + 2, tail))
            if h:
                forms.append([h, kind[i + 2][parent]])
            if t:
                forms.append([kind[i][parent], t])
            for child in range(parent + 1, named):
                forms.append([kind[i][child], kind[i + 1][child], kind[i + 2][parent],
                              attachments[child][head]])
                forms.append([kind[i][parent], kind[i + 1][child], kind[i + 2][child],
                              attachments[child][tail]])
        if body[i] == body[i + 2]:
            some(forms)
        else:
            cnf.extend([-v for v in form] for form in forms)
        count["lag_two"] += 1
    for a, label in enumerate(body):
        for b in range(a + 3, min(len(body), a + 8)):
            if body[b] != label:
                continue
            options = [[kind[i][u], kind[j][u]]
                       for i, j in itertools.combinations(range(a, b + 1), 2) for u in range(named)]
            options += [[lit] for i in range(a, b) for (j, _), lit in arcs[i].items() if j <= b]
            some(options)
            count["short_repeat"] += 1
    return next_var, cnf, kind, arcs, attachments, count
