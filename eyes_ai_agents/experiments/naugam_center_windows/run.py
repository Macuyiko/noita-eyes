import hashlib
import itertools
import json
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PARAM = (83, 33, 8, 41)


def choose_schedule(word):
    best = None
    goal = min(8, len(word) - len(set(word)))
    for cut in range(len(word) + 1):
        left, right = cut, cut
        order = []
        seen = set()
        repeats = 0
        cost = 0
        while left or right < len(word):
            choices = []
            for t in [left - 1, right]:
                if not 0 <= t < len(word):
                    continue
                same = (abs(q - t) for q, c in enumerate(word)
                        if q != t and c == word[t] and (q < left or q >= right))
                choices.append((word[t] not in seen, min(same, default=len(word)), t))
            fresh, _, t = min(choices)
            if t < left:
                left -= 1
            else:
                right += 1
            if repeats < goal:
                cost += fresh
            repeats += not fresh
            seen.add(word[t])
            order.append(t)
        candidate = (cost, cut, order)
        if best is None or candidate < best:
            best = candidate
    return best[1:]


def search(word, param, cut, order, cap):
    n, d, s, k = param
    boards = [list(range(n)), list(range(n))]
    locations = [list(range(n)), list(range(n))]
    binding = {}
    used = [False] * n
    heads = [None] * len(word)
    nodes = 0
    steps = []
    for t in order:
        side = int(t >= cut)
        shift = (t - cut) * s - (0 if side else d)
        slots = [(h - shift) % n for h in range(k)]
        offset = d if side else -d
        moves = [(h, q, (q + offset) % n) for h, q in enumerate(slots)]
        steps.append((t, side, shift, moves))

    def visit(depth):
        nonlocal nodes
        nodes += 1
        if depth == len(word):
            return True
        if nodes >= cap:
            raise TimeoutError
        t, side, shift, moves = steps[depth]
        board, loc = boards[side], locations[side]
        c = word[t]
        fresh = c not in binding
        if not fresh:
            h = (loc[binding[c]] + shift) % n
            if h >= k:
                return False
            moves = (moves[h],)
        for h, q, j in moves:
            origin, other = board[q], board[j]
            if fresh:
                if used[origin]:
                    continue
                binding[c] = origin
                used[origin] = True
            board[q], board[j] = other, origin
            loc[origin], loc[other] = j, q
            heads[t] = h
            if visit(depth + 1):
                return True
            board[q], board[j] = origin, other
            loc[origin], loc[other] = q, j
            if fresh:
                used[origin] = False
                del binding[c]
        return False

    try:
        found = visit(0)
    except TimeoutError:
        return dict(status="UNKNOWN", nodes=nodes)
    if not found:
        return dict(status="EXHAUSTED", nodes=nodes)
    rename = {origin: c for c, origin in binding.items()}
    spare = iter(c for c in range(n) if c not in binding)
    key = []
    for q in range(n):
        origin = boards[0][(q + cut * s) % n]
        key.append(rename[origin] if origin in rename else next(spare))
    assert encode(key, heads, param) == word
    return dict(status="WITNESS", nodes=nodes, key=key, heads=heads)


def encode(key, heads, param):
    n, d, s, k = param
    board = key[:]
    word = []
    for h in heads:
        word.append(board[h])
        j = (h + d) % n
        board[h], board[j] = board[j], board[h]
        if s:
            board = board[-s:] + board[:-s]
    return word


def schedules(word):
    order = list(range(len(word)))
    return [(0, order), (len(word), order[::-1]), choose_schedule(word)]


def tiny():
    param = (5, 2, 1, 2)
    def canonical(word):
        labels = {}
        return tuple(labels.setdefault(c, len(labels)) for c in word)
    checked = 0
    for length in range(2, 7):
        valid = {canonical(encode(list(range(5)), w, param))
                 for w in itertools.product(range(2), repeat=length)}
        for pattern in {canonical(w) for w in itertools.product(range(5), repeat=length)}:
            word = list(pattern)
            for cut, order in schedules(word):
                result = search(word, param, cut, order, 100000)
                assert result["status"] == ("WITNESS" if pattern in valid else "EXHAUSTED")
                checked += 1
    return checked


def intervals(rows):
    for panel, row in enumerate(rows):
        for width in [16, 24, 32, len(row) - 1]:
            start = min(range(1, len(row) - width + 1),
                        key=lambda i: (len(set(row[i:i + width])), i))
            yield panel, start, start + width


def main():
    result_path = HERE / "result.json"
    assert not result_path.exists()
    paths = [ROOT / f"experiments/naugam_frequency_tempering/source{i}.json" for i in range(2)]
    corpus = ROOT / "data/corpus.json"
    source_keys = []
    datasets = []
    for path in paths:
        src = json.loads(path.read_bytes())
        assert all(encode(src["key"], heads, PARAM) == row and all(0 <= h < 41 for h in heads[1:])
                   for row, heads in zip(src["rows"], src["words"], strict=True))
        source_keys.append(hashlib.sha256(bytes(src["key"])).hexdigest())
        datasets.append(src["rows"])
    raw = json.loads(corpus.read_bytes())
    datasets.append([raw["full"][name] for name in raw["names"]])
    cases = []
    checked = tiny()
    for case, rows in enumerate(datasets):
        assert sum(map(len, rows)) == 1036
        arms = []
        for a in range(3):
            begin = time.perf_counter()
            answers = []
            for panel, start, end in intervals(rows):
                if time.perf_counter() - begin >= 180:
                    break
                word = rows[panel][start:end]
                cut, order = schedules(word)[a]
                answer = search(word, PARAM, cut, order, 100000)
                if case < 2:
                    assert answer["status"] != "EXHAUSTED"
                answers.append(dict(interval=[panel, start, end], cut=start + cut, order=order, **answer))
            arms.append(dict(seconds=time.perf_counter() - begin, answers=answers))
            print(case, a, dict(Counter(r["status"] for r in answers)), round(arms[-1]["seconds"], 2), flush=True)
        cases.append(arms)
    paths += [corpus, HERE / "PLAN.md", HERE / "run.py"]
    hashes = {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    result_path.write_text(json.dumps(dict(hashes=hashes, source_key_hashes=source_keys, cases=cases, tiny_checks=checked), indent=2))


if __name__ == "__main__":
    main()
