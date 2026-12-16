import time


def maps(recipe):
    forward, inverse = [], []
    for u, z in enumerate(recipe):
        row = list(range(83))
        h, t = 2 * u + 1, 2 * u + 2
        row[h], row[t], row[z] = z, h, t
        forward.append(row)
        inverse.append([row.index(i) for i in range(83)])
    return forward, inverse


def finish(body, a, b, record, max_nodes=200000, seconds=15):
    start = time.monotonic()
    chart, anchor = record["recipe"], record["word"]
    assert len(anchor) == b - a and len(chart) == 41
    fwd, back = maps(chart)
    first = list(range(83))
    final = first[:]
    mapping, inverse = {}, {}
    for u, label in zip(anchor, body[a:b], strict=True):
        card = final[2 * u + 1]
        assert mapping.setdefault(card, label) == label
        assert inverse.setdefault(label, card) == card
        final = [final[pos] for pos in fwd[u]]
    initial_bindings = len(mapping)
    prefix, suffix = [], []
    nodes, best = 0, b - a
    timed = False

    def options(state, label, reverse):
        require = inverse.get(label)
        side = 2 if reverse else 1
        if require is not None:
            site = state.index(require)
            return [(site, require)] if site >= side and site % 2 == side % 2 else []
        return [(site, state[site]) for site in range(side, 83, 2) if state[site] not in mapping]

    def visit(i, j, left, right):
        nonlocal nodes, best, timed
        best = max(best, j - i)
        if i == 0 and j == len(body):
            return True
        if nodes >= max_nodes or (nodes % 256 == 0 and time.monotonic() - start >= seconds):
            timed = True
            return False
        nodes += 1
        left_choices = options(left, body[i - 1], True) if i else None
        right_choices = options(right, body[j], False) if j < len(body) else None
        if left_choices == [] or right_choices == []:
            return False
        choose_left = right_choices is None or (left_choices is not None and len(left_choices) <= len(right_choices))
        target = body[i - 1] if choose_left else body[j]
        for pos, old_card in left_choices if choose_left else right_choices:
            fresh = target not in inverse
            if fresh:
                mapping[old_card], inverse[target] = target, old_card
            if choose_left:
                u = (pos - 2) // 2
                prefix.append(u)
                solved = visit(i - 1, j, [left[q] for q in back[u]], right)
                if solved:
                    return True
                prefix.pop()
            else:
                u = (pos - 1) // 2
                suffix.append(u)
                solved = visit(i, j + 1, left, [right[q] for q in fwd[u]])
                if solved:
                    return True
                suffix.pop()
            if fresh:
                del mapping[old_card]
                del inverse[target]
            if timed:
                break
        return False

    solved = visit(a, b, first, final)
    row = {"status": "SAT" if solved else "UNKNOWN" if timed else "EXHAUSTED",
           "nodes": nodes, "best_cells": best, "initial_bindings": initial_bindings,
           "seconds": time.monotonic() - start}
    if solved:
        word = prefix[::-1] + anchor + suffix
        final_map = mapping | dict(zip(sorted(set(range(83)) - mapping.keys()),
                                       sorted(set(range(83)) - inverse.keys()), strict=True))
        identity_at_body_start = first
        for u in prefix:
            identity_at_body_start = [identity_at_body_start[q] for q in back[u]]
        row["word"] = word
        row["deck"] = [final_map[c] for c in identity_at_body_start]
        row["recipe"] = chart
    return row
