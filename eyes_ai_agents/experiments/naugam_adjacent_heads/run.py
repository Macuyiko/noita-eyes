import hashlib
import itertools
import json
import random
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N921 = HERE.parent / "naugam_layer_matching" / "result.json"
PARAM = (83, 33, 8, 41)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rotate(mask, offset, n):
    offset %= n
    return ((mask << offset) | (mask >> (n - offset))) & ((1 << n) - 1)


def indices(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def swap(mask, x, y):
    return mask ^ ((x | y) if bool(mask & x) != bool(mask & y) else 0)


def pair_relation(layers, codes, param, cap):
    n, d, s, k = param
    a, b, c = layers
    mid = [rotate(v, -s, n) for v in b]
    after = [rotate(v, -2*s, n) for v in c]
    first, second = codes
    others = [(a[i], mid[i], after[i]) for i in range(n)
              if i not in codes and (a[i] & mid[i] & after[i]).bit_count() < 5]
    result = [0] * cap
    second_heads = [(h, 1 << ((h-s) % n), 1 << ((h-s+d) % n)) for h in range(k)]
    for h0 in indices(a[first] & ((1 << cap) - 1)):
        x0, y0 = 1 << h0, 1 << ((h0+d) % n)
        if not mid[first] & y0:
            continue
        second_preimage = swap(a[second], x0, y0) & mid[second]
        for h1, x1, y1 in second_heads:
            if (x1 == y0) != (first == second):
                continue
            if not second_preimage & x1 or not after[second] & y1:
                continue
            if first != second and not after[first] & swap(y0, x1, y1):
                continue
            for left, middle, right in others:
                viable_middle = swap(left & ~x0, x0, y0) & middle & ~x1
                if not swap(viable_middle, x1, y1) & right:
                    break
            else:
                result[h0] |= 1 << h1
    return result


def literal_pair(layers, codes, param, h0, h1, positions=None):
    n, d, s, _ = param
    def step(h):
        p = list(range(n))
        j = (h+d) % n
        p[h], p[j] = p[j], p[h]
        return [(q+s) % n for q in p]
    first, second = step(h0), step(h1)
    for c, mask in enumerate(layers[0]):
        if positions is not None:
            mask &= 1 << positions[0][c]
        for p in indices(mask):
            q = first[p]
            r = second[q]
            if (p == h0) != (c == codes[0]) or (q == h1) != (c == codes[1]):
                continue
            if not layers[1][c] >> q & 1 or not layers[2][c] >> r & 1:
                continue
            if positions is not None and (q != positions[1][c] or r != positions[2][c]):
                continue
            break
        else:
            return False
    return True


def chain(relations, caps):
    forward = [(1 << caps[0]) - 1]
    for edges in relations:
        reach = 0
        for h in indices(forward[-1]):
            reach |= edges[h]
        forward.append(reach)
    backward = [(1 << caps[-1]) - 1]
    for edges in reversed(relations):
        backward.append(sum(1 << h for h, choices in enumerate(edges) if choices & backward[-1]))
    backward.reverse()
    return [[edges[h] & backward[i+1] if forward[i] >> h & 1 else 0
             for h in range(caps[i])] for i, edges in enumerate(relations)]


def preflight():
    rng = random.Random(922000)
    checked = 0
    for _ in range(1600):
        n = 5
        param = (n, rng.randrange(1, n), rng.randrange(n), rng.randrange(1, n+1))
        cap = rng.choice([n, param[3]])
        codes = [rng.randrange(n) for _ in range(2)]
        layers = [[rng.randrange(1 << n) if rng.random() < .6 else (1 << n)-1
                   for _ in range(n)] for _ in range(3)]
        got = pair_relation(layers, codes, param, cap)
        for x, y in itertools.product(range(cap), range(param[3])):
            assert bool(got[x] >> y & 1) == literal_pair(layers, codes, param, x, y)
            checked += 1
    for _ in range(200):
        caps = [rng.randrange(1, 4) for _ in range(5)]
        relations = [[rng.randrange(1 << b) for _ in range(a)] for a, b in zip(caps, caps[1:])]
        expected = [[0] * cap for cap in caps[:-1]]
        for word in itertools.product(*(range(cap) for cap in caps)):
            if all(relations[t][a] >> b & 1 for t, (a, b) in enumerate(zip(word, word[1:]))):
                for t, (a, b) in enumerate(zip(word, word[1:])):
                    expected[t][a] |= 1 << b
        assert chain(relations, caps) == expected
    return dict(pair_checks=checked, chain_checks=200)


def trace(source, panel):
    board = source["key"][:]
    out = []
    for c, h in zip(source["rows"][panel], source["words"][panel], strict=True):
        assert board[h] == c
        out.append([board.index(i) for i in range(83)])
        j = (h+33) % 83
        board[h], board[j] = board[j], board[h]
        board = board[-8:] + board[:-8]
    out.append([board.index(i) for i in range(83)])
    return out


def summarize(row, caps, edges, supported):
    full = [((1 << c)-1) for c in caps]
    unary = full[:]
    final = full[:]
    for choices, domains in [(edges, unary), (supported, final)]:
        for t, relation in enumerate(choices):
            first = second = 0
            for h, mask in enumerate(relation):
                if mask:
                    first |= 1 << h
                    second |= mask
            domains[t] &= first
            domains[t+1] &= second
    binary_only = 0
    for t, relation in enumerate(supported):
        for h in indices(final[t]):
            next_same = 1 << ((h + 33 + 8) % 83)
            expected = final[t+1] & (next_same if row[t] == row[t+1] else ~next_same)
            assert not relation[h] & ~expected
            binary_only += (expected & ~relation[h]).bit_count()
    count = lambda groups: sum(mask.bit_count() for group in groups for mask in group)
    return dict(candidate_pairs=sum(a*b for a,b in zip(caps,caps[1:])), locally_supported=count(edges),
                chain_supported=count(supported), unary_before_chain=sum(x.bit_count() for x in unary),
                unary_after_chain=sum(x.bit_count() for x in final), binary_exclusions_beyond_unary_and_immediate=binary_only,
                empty_head_domain=any(not x for x in final))


def main():
    output = HERE / "result.json"
    assert not output.exists()
    old = json.loads(N921.read_bytes())
    input_paths = [ROOT / f"experiments/naugam_frequency_tempering/source{i}.json" for i in range(2)]
    sources = [json.loads(p.read_bytes()) for p in input_paths]
    corpus = ROOT / "data/corpus.json"
    raw = json.loads(corpus.read_bytes())
    sets = [s["rows"] for s in sources] + [[raw["full"][name] for name in raw["names"]]]
    tiny = preflight()
    results = []
    for i, (rows, earlier) in enumerate(zip(sets, old["outcomes"], strict=True)):
        assert sum(map(len, rows)) == 1036 and earlier["status"] == "FIXED_POINT"
        start = time.perf_counter()
        panels = []
        for p, (row, domains) in enumerate(zip(rows, earlier["domains"], strict=True)):
            if time.perf_counter() - start >= 120:
                break
            caps = [83] + [41]*(len(row)-1)
            edges = [pair_relation(domains[t:t+3], row[t:t+2], PARAM, caps[t]) for t in range(len(row)-1)]
            supported = chain(edges, caps)
            if i < 2:
                positions = trace(sources[i], p)
                for t, (h0, h1) in enumerate(zip(sources[i]["words"][p], sources[i]["words"][p][1:])):
                    assert supported[t][h0] >> h1 & 1
                    assert literal_pair(domains[t:t+3], row[t:t+2], PARAM, h0, h1, positions[t:t+3])
            panels.append(dict(summary=summarize(row, caps, edges, supported), local=edges, chain=supported))
        results.append(dict(panels=panels, seconds=time.perf_counter()-start))
        print(i, len(panels), {name: sum(p["summary"][name] for p in panels)
                               for name in panels[0]["summary"]}, round(results[-1]["seconds"], 3), flush=True)
    dependencies = input_paths + [corpus, N921, HERE / "PLAN.md", HERE / "run.py"]
    output.write_text(json.dumps(dict(hashes={p.relative_to(ROOT).as_posix(): sha(p) for p in dependencies},
        key_hashes=[hashlib.sha256(bytes(s["key"])).hexdigest() for s in sources], preflight=tiny, results=results)))


if __name__ == "__main__":
    main()
