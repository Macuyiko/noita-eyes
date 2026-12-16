import hashlib
import itertools
import json
import sys
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREV = HERE.parent / "naugam_center_windows"
sys.path.insert(0, str(PREV))
from run import encode

PARAM = (83, 33, 8, 41)
CAP = 100000


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare(word, param, cut, order):
    n, d, s, k = param
    steps = []
    sides = [[], []]
    for t in order:
        side = int(t >= cut)
        shift = ((t - cut) * s - (0 if side else d)) % n
        offset = d if side else -d
        moves = [(h, (h - shift) % n, (h - shift + offset) % n) for h in range(k)]
        step = (t, side, shift, moves)
        sides[side].append(step)
        steps.append(step)
    full = (1 << n) - 1
    tables = []
    transitions = []
    for side in sides:
        table = [{c: full for c in set(word)}]
        counts = []
        for t, _, shift, moves in reversed(side):
            active = sum(1 << q for _, q, _ in moves)
            passive = sum(1 << j for _, _, j in moves)
            stay = sum(1 << q for q in range(n)
                       if k > bool(active >> q & 1) + bool(passive >> q & 1))
            offset = (moves[0][2] - moves[0][1]) % n
            def rotate(bits, amount):
                return ((bits << amount) | (bits >> (n - amount))) & full
            old = table[-1]
            new = {}
            for c, domain in old.items():
                if c == word[t]:
                    new[c] = active & rotate(domain, (-offset) % n)
                else:
                    new[c] = (domain & stay) | (passive & rotate(domain, offset))
            table.append(new)
            counts.append((active, passive, stay))
        tables.append(table[::-1])
        transitions.append(counts[::-1])
    return steps, sides, tables


def audit_tables(word, param, cut, sides, tables):
    n, d, s, k = param
    checked = 0
    for side, schedule in enumerate(sides):
        for i, (t, _, _, _) in enumerate(schedule):
            # Calculate physical-frame preimages, and convert independently to cut slots.
            from_clock = ((t + (not side) - cut) * s) % n
            to_clock = ((t + side - cut) * s) % n
            # Group candidate predecessor bits by resulting slot for each observation.
            read_from = [0] * n
            silent_from = [0] * n
            for p in range(n):
                origin_bit = 1 << ((p - from_clock) % n)
                if side:
                    active, passive = p, (p - d) % n
                    read_to, passive_to, still = (p + d + s) % n, (p - d + s) % n, (p + s) % n
                else:
                    active, passive = (p - s - d) % n, (p - s) % n
                    read_to, passive_to, still = active, (passive + d) % n, passive
                if active < k:
                    read_from[(read_to - to_clock) % n] |= origin_bit
                if passive < k:
                    silent_from[(passive_to - to_clock) % n] |= origin_bit
                if k > (active < k) + (passive < k):
                    silent_from[(still - to_clock) % n] |= origin_bit
            cache = {}
            for c, mask in tables[side][i + 1].items():
                condition = c == word[t]
                key = (condition, mask)
                if key not in cache:
                    predecessors = read_from if condition else silent_from
                    bits = mask
                    union = 0
                    while bits:
                        bit = bits & -bits
                        union |= predecessors[bit.bit_length() - 1]
                        bits ^= bit
                    cache[key] = union
                assert tables[side][i][c] == cache[key]
                checked += 1
    return checked


def search(word, param, cut, order):
    n, _, s, _ = param
    assert param[1] % n
    steps, sides, tables = prepare(word, param, cut, order)
    checks = audit_tables(word, param, cut, sides, tables)
    boards = [list(range(n)), list(range(n))]
    locations = [list(range(n)), list(range(n))]
    # pair each bound label with its interior origin
    bindings = {}
    used = [False] * n
    heads = [None] * len(word)
    front = [0, 0]
    nodes = candidates = rejected = 0

    def visit(depth):
        nonlocal nodes, candidates, rejected
        nodes += 1
        if depth == len(word):
            return True
        if nodes >= CAP:
            raise TimeoutError
        t, side, shift, moves = steps[depth]
        board, loc = boards[side], locations[side]
        c = word[t]
        fresh = c not in bindings
        if not fresh:
            h = (loc[bindings[c]] + shift) % n
            if h >= len(moves):
                return False
            moves = (moves[h],)
        active_table = tables[side][front[side] + 1]
        other_table = tables[1 - side][front[1 - side]]
        other_loc = locations[1 - side]
        front[side] += 1
        for h, q, j in moves:
            origin, other = board[q], board[j]
            if fresh and used[origin]:
                continue
            candidates += 1
            if fresh and not other_table[c] >> other_loc[origin] & 1:
                rejected += 1
                continue
            if fresh:
                bindings[c] = origin
                used[origin] = True
            board[q], board[j] = other, origin
            loc[origin], loc[other] = j, q
            if all(active_table[label] >> loc[card] & 1 for label, card in bindings.items()):
                heads[t] = h
                if visit(depth + 1):
                    return True
            else:
                rejected += 1
            board[q], board[j] = origin, other
            loc[origin], loc[other] = q, j
            if fresh:
                used[origin] = False
                del bindings[c]
        front[side] -= 1
        return False

    try:
        found = visit(0)
        status = "WITNESS" if found else "EXHAUSTED"
    except TimeoutError:
        status = "UNKNOWN"
    result = dict(status=status, nodes=nodes, rejected=rejected, candidates=candidates, table_checks=checks)
    if status == "WITNESS":
        rename = {origin: c for c, origin in bindings.items()}
        spare = iter(c for c in range(n) if c not in bindings)
        key = []
        for q in range(n):
            origin = boards[0][(q + cut * s) % n]
            key.append(rename[origin] if origin in rename else next(spare))
        assert encode(key, heads, param) == word
        result.update(key=key, heads=heads)
    return result


def tiny():
    param = (5, 2, 1, 2)
    def signature(word):
        word = list(word)
        return tuple(word.index(c) for c in word)
    checked = 0
    for length in range(2, 7):
        valid = {signature(encode(list(range(5)), heads, param))
                 for heads in itertools.product(range(2), repeat=length)}
        representatives = {}
        for word in itertools.product(range(5), repeat=length):
            representatives.setdefault(signature(word), list(word))
        for sig, word in representatives.items():
            for cut in range(length + 1):
                order = list(range(cut - 1, -1, -1)) + list(range(cut, length))
                expected = "WITNESS" if sig in valid else "EXHAUSTED"
                assert search(word, param, cut, order)["status"] == expected
                checked += 1
    return checked


def main():
    result_path = HERE / "result.json"
    assert not result_path.exists()
    prior = json.loads((PREV / "result.json").read_bytes())
    paths = [ROOT / f"experiments/naugam_frequency_tempering/source{i}.json" for i in range(2)]
    sources = [json.loads(path.read_bytes()) for path in paths]
    for source in sources:
        for row, heads in zip(source["rows"], source["words"], strict=True):
            assert encode(source["key"], heads, PARAM) == row and all(0 <= h < 41 for h in heads[1:])
    corpus = ROOT / "data/corpus.json"
    raw = json.loads(corpus.read_bytes())
    datasets = [s["rows"] for s in sources] + [[raw["full"][name] for name in raw["names"]]]
    cases = []
    checked = tiny()
    for i, rows in enumerate(datasets):
        assert sum(map(len, rows)) == 1036
        begin = time.perf_counter()
        answers = []
        for old in prior["cases"][i][2]["answers"]:
            if time.perf_counter() - begin >= 180:
                break
            panel, start, end = old["interval"]
            r = search(rows[panel][start:end], PARAM, old["cut"] - start, old["order"])
            if i < 2:
                assert r["status"] != "EXHAUSTED"
            if old["status"] == "WITNESS":
                assert r["status"] == "WITNESS" and r["nodes"] <= old["nodes"] and r["key"] == old["key"]
            answers.append(dict(interval=old["interval"], **r))
        cases.append(dict(answers=answers, seconds=time.perf_counter() - begin))
        print(i, Counter(a["status"] for a in answers), round(cases[-1]["seconds"], 3), flush=True)
    paths += [corpus, HERE / "PLAN.md", HERE / "run.py", PREV / "run.py", PREV / "result.json"]
    result_path.write_text(json.dumps(dict(hashes={p.relative_to(ROOT).as_posix(): digest(p) for p in paths},
        key_hashes=[hashlib.sha256(bytes(s["key"])).hexdigest() for s in sources], cases=cases, tiny_checks=checked), indent=2))


if __name__ == "__main__":
    main()
