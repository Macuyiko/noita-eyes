from pysat.card import CardEnc, EncType
from pysat.formula import IDPool


def previous_next(sequence):
    groups = {}
    edges = [len(sequence)] * len(sequence)
    for i, symbol in enumerate(sequence):
        if symbol in groups:
            edges[groups[symbol]] = i
        groups[symbol] = i
    return edges


def encode(body, chart, windows, limit, pins=None):
    n = len(body)
    named, width = 3, 7
    reflection = (0, 2, 1, 4, 3, 6, 5)
    names, lines = IDPool(), []

    def cap(xs, bound=1):
        if len(xs) > bound:
            lines.extend(CardEnc.atmost(xs, bound, vpool=names, encoding=EncType.seqcounter).clauses)

    def exact(xs):
        lines.append(xs)
        cap(xs)

    def same(a, b):
        if a and b:
            lines.extend(([-a, b], [-b, a]))
        elif a or b:
            lines.append([-(a or b)])

    def half(message, attachments, reverse, word):
        def key(*args):
            return names.id((reverse, *args))

        kind = [[key("kind", i, k) for k in range(named + width)] for i in range(n)]
        times = [[{k: key("time", i, s, k) for k in range(i, n + 1)} for s in range(width)]
                 for i in range(n + 1)]
        arcs = [{} for _ in body]
        incoming = [[[] for _ in range(width)] for _ in body]
        ends = []
        for stage in times:
            for slot in stage:
                exact(list(slot.values()))
        for i, jump in enumerate(previous_next(message)):
            exact(kind[i])
            before, after = times[i:i + 2]
            for u in range(named):
                choose = kind[i][u]
                head, tail, z = 2 * u + 1, 2 * u + 2, attachments[u]
                image = list(range(width))
                image[z], image[tail], image[head] = tail, head, z
                lines.extend(([-choose, before[head][i]], [-choose, after[tail][jump]]))
                for site, origin in enumerate(image):
                    if origin != head:
                        lines.extend([-choose, -condition, before[origin][k]]
                                     for k, condition in after[site].items())
            for site in range(width):
                choose = kind[i][site + named]
                for unaffected in set(range(width)) - {site}:
                    lines.extend([-choose, -flag, before[unaffected][k]] for k, flag in after[unaffected].items())
                choices = []
                for k in range(i + 1, n + 1):
                    if jump < n and k + (1 if site % 2 else 2) > jump:
                        continue
                    edge = arcs[i][k, site] = key("edge", i, k, site)
                    choices.append(edge)
                    lines.extend(([-edge, choose], [-edge, before[site][k]]))
                    if k == n:
                        ends.append(edge)
                    else:
                        incoming[k][site].append(edge)
                        lines.extend(([-edge, kind[k][site + named]], [-edge, times[k + 1][site][jump]]))
                lines.append([-choose, *choices])
        if limit is not None:
            cap(ends, limit)
        for groups in incoming:
            cap([lit for group in groups for lit in group])
        if word is not None:
            for i, (u, j) in enumerate(zip(word, previous_next(word), strict=True)):
                lines.append([kind[i][u] if u < named else arcs[i][j, attachments[u]]])
        return kind, arcs, incoming

    a, x, ix = half(body, chart, False, pins)
    b, y, iy = half(body[::-1], [reflection[s] for s in chart], True, pins[::-1] if pins is not None else None)
    for i in range(n):
        r = n - 1 - i
        for u in range(named):
            same(a[i][u], b[r][u])
        for s, v in enumerate(reflection):
            same(a[i][s + named], b[r][v + named])
            for j in range(i + 1, n):
                same(x[i].get((j, s)), y[n - 1 - j].get((r, v)))
            for edge, choose, ins in ((x[i].get((n, s)), b[r][v + named], iy[r][v]),
                                      (y[r].get((n, v)), a[i][s + named], ix[i][s])):
                lines.append([-choose, *ins, *([edge] if edge else [])])
                if edge:
                    lines.append([-edge, choose])
                    lines.extend([-edge, -e] for e in ins)
    first, second, length = windows
    for k in range(length):
        i, j = first + k, second + k
        for c, d in zip(a[i], a[j], strict=True):
            same(c, d)
        for m in range(k + 1, length):
            for s in range(width):
                same(x[i].get((first + m, s)), x[j].get((second + m, s)))
        reaches = {p: names.id(("reach", i, p)) for p in range(i, j)}
        lines.append([*a[i][:named], reaches[i]])
        for p, flag in reaches.items():
            filtered = []
            for (dest, _), edge in x[p].items():
                if dest <= j:
                    filtered.append(edge)
                    if dest < j:
                        lines.append([-flag, -edge, reaches[dest]])
            lines.append([-flag, *filtered])
    return names.top, lines, a, x


