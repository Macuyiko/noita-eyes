from pysat.card import CardEnc, EncType
from pysat.formula import IDPool


def successors(word):
    last = {}
    answer = [len(word)] * len(word)
    for i in reversed(range(len(word))):
        answer[i] = last.get(word[i], len(word))
        last[word[i]] = i
    return answer


def encode(body, recipe, known, budget):
    n = len(body)
    names, cnf = IDPool(), []
    link = [(38 + i, 73 + i) for i in range(30)]

    def cap(xs, bound=1):
        if len(xs) > bound:
            cnf.extend(CardEnc.atmost(xs, bound, vpool=names, encoding=EncType.seqcounter).clauses)

    def equate(a, b, unless=()):
        if a and b:
            cnf.extend(([-a, b, *unless], [-b, a, *unless]))
        elif a or b:
            cnf.append([-(a or b), *unless])

    def after(sequence, mirror):
        ids = lambda *key: names.id((mirror, *key))
        kinds = [[ids("kind", i, k) for k in range(4)] for i in range(n)]
        times = [[{t: ids("time", i, s, t) for t in range(i, n + 1)} for s in range(3)]
                 for i in range(n + 1)]
        incoming = [[[] for _ in range(3)] for _ in range(n)]
        ends = [[] for _ in range(3)]
        arcs = [{} for _ in range(n)]
        side = (0, 2, 1) if mirror else (0, 1, 2)
        for i, jump in enumerate(successors(sequence)):
            typ = kinds[i]
            cnf.append(typ)
            cap(typ)
            before, nxt = times[i:i + 2]
            for slot in before:
                options = list(slot.values())
                cnf.append(options)
                cap(options)
            parent = typ[0]
            cnf.extend(([-parent, before[1][i]], [-parent, nxt[2][jump]]))
            for a, b in ((0, 1), (2, 0)):
                cnf.extend([-parent, -lit, before[a][j]] for j, lit in nxt[b].items())
            for s in range(3):
                member = typ[s + 1]
                for other in set(range(3)) - {s}:
                    cnf.extend([-member, -lit, before[other][j]] for j, lit in nxt[other].items())
                eligible = list(range(i + 1, min(n, jump - (s != 1) if jump < n else n)))
                if jump == n:
                    eligible.append(n)
                options = []
                for j in eligible:
                    arc = arcs[i][j, s] = ids("arc", i, s, j)
                    options.append(arc)
                    cnf.extend(([-arc, member], [-arc, before[s][j]]))
                    if j == n:
                        ends[s].append(arc)
                    else:
                        incoming[j][s].append(arc)
                        cnf.extend(([-arc, kinds[j][s + 1]], [-arc, times[j + 1][s][jump]]))
                cnf.append([-member, *options])
        cnf.extend([list(slot.values()) for slot in times[n]])
        for ins in incoming:
            cap([a for group in ins for a in group])
        for s, options in enumerate(ends):
            cap(options, recipe[1:].count(side[s]))
        if known is not None:
            word = known[::-1] if mirror else known
            for i, (u, j) in enumerate(zip(word, successors(word), strict=True)):
                if u == 0:
                    cnf.append([kinds[i][0]])
                else:
                    cnf.append([arcs[i][j, side[recipe[u]]]])
        return kinds, arcs, incoming

    kinds, arcs, ins = after(body, False)
    rev_kinds, rev_arcs, rev_ins = after(body[::-1], True)
    slots = (0, 2, 1)
    for i in range(n):
        r = n - 1 - i
        equate(kinds[i][0], rev_kinds[r][0])
        for s, v in enumerate(slots):
            equate(kinds[i][s + 1], rev_kinds[r][v + 1])
            for j in range(i + 1, n):
                equate(arcs[i].get((j, s)), rev_arcs[n - 1 - j].get((r, v)))
            for term, typ, arrivals in (
                (arcs[i].get((n, s)), rev_kinds[r][v + 1], rev_ins[r][v]),
                (rev_arcs[r].get((n, v)), kinds[i][s + 1], ins[i][s]),
            ):
                if term:
                    cnf.extend(([-term, typ], *([-term, -a] for a in arrivals)))
                cnf.append([-typ, *arrivals, *([term] if term else [])])
    drops = [names.id(("drop", i)) for i in range(len(link))]
    cap(drops, budget)
    for (a, b), drop in zip(link, drops, strict=True):
        reach = {j: names.id(("reach", a, j)) for j in range(a, b)}
        cnf.append([drop, kinds[a][0], reach[a]])
        for k in range(4):
            equate(kinds[a][k], kinds[b][k], [drop])
        for i, flag in reach.items():
            path = []
            for (j, _), arc in arcs[i].items():
                if j <= b:
                    path.append(arc)
                    if j < b:
                        cnf.append([-flag, -arc, reach[j]])
            cnf.append([-flag, *path])
    for k, (a, b) in enumerate(link):
        for j in range(k + 1, len(link)):
            c, d = link[j]
            for s in range(3):
                equate(arcs[a].get((c, s)), arcs[b].get((d, s)), drops[k:j + 1])
    return names.top, cnf, kinds, arcs, drops


def recover(body, recipe, model, kinds, arcs):
    word = [None] * len(body)
    used = set()
    next_use = {}
    for i, options in enumerate(arcs):
        if kinds[i][0] in model:
            word[i] = 0
        else:
            (j, s), = (key for key, var in options.items() if var in model)
            next_use[i] = j, s
            used.add(j)
    available = [iter([u for u in range(1, 41) if recipe[u] == s]) for s in range(3)]
    for start in sorted(next_use.keys() - used):
        i = start
        code = next(available[next_use[i][1]])
        while i < len(body):
            assert word[i] is None
            word[i] = code
            i, _ = next_use[i]
    chart, forward, reverse = list(range(83)), {}, {}
    for u, emitted in zip(word, body, strict=True):
        h, t, s = 2 * u + 1, 2 * u + 2, recipe[u]
        card = chart[h]
        assert forward.setdefault(card, emitted) == emitted
        assert reverse.setdefault(emitted, card) == card
        chart[s], chart[h], chart[t] = chart[t], chart[s], chart[h]
    forward.update(zip(sorted(set(range(83)) - forward.keys()),
                       sorted(set(range(83)) - reverse.keys()), strict=True))
    return {"word": word, "deck": [forward[i] for i in range(83)]}


