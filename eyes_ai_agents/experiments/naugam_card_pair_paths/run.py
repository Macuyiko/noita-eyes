import ctypes
import hashlib
import itertools
import json
import random
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N921 = HERE.parent / "naugam_layer_matching/result.json"
N922 = HERE.parent / "naugam_adjacent_heads/result.json"
PARAM = (83, 33, 8, 41)
LIMIT = (1 << 64) - 1
U64 = ctypes.c_uint64
I32 = ctypes.c_int


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def pack(values):
    flat = [half for v in values for half in (v & LIMIT, v >> 64)]
    return (U64 * len(flat))(*flat)


def build():
    compiler = Path(read(HERE.parent / "naugam_origin_dfs/build.json")["compiler"])
    dll = HERE / "paths.dll"
    args = [str(compiler), "cc", "-O3", "-shared", "-o", str(dll), str(HERE / "paths.c")]
    subprocess.run(args, check=True)
    record = dict(args=args, compiler_sha256=sha(compiler), dll_sha256=sha(dll))
    (HERE / "build.json").write_text(json.dumps(record, indent=2))
    func = ctypes.CDLL(str(dll)).card_paths
    func.argtypes = [I32]*4 + [ctypes.POINTER(I32)]*2 + [ctypes.POINTER(U64)]*4
    func.restype = I32
    return func


def wrapper(func, param, caps, pairs):
    n, d, s, _ = param
    length = len(caps)
    packed = pack(v for edge in pairs for v in edge + [0]*(n-len(edge)))
    caps_array = (I32 * length)(*caps)
    out = (U64 * (2*n*(length-1)))()
    root = (U64 * 2)()

    def call(emit, positions):
        flags = (I32 * length)(*emit)
        assert func(n, d, s, length, caps_array, flags, pack(positions), packed, out, root) == 1
        return [[out[j] | (out[j+1] << 64) for j in range(2*t*n, 2*(t*n+caps[t]), 2)]
                for t in range(length-1)], root[0] | (root[1] << 64)
    return call


def literal_tiny(param, caps, pairs, emit, positions):
    n, d, s, _ = param
    moves = []
    for h in range(n):
        slots = list(range(n))
        j = (h+d) % n
        slots[h], slots[j] = slots[j], slots[h]
        moves.append([(q+s) % n for q in slots])
    supported = [[0] * cap for cap in caps[:-1]]
    root = 0
    for heads in itertools.product(*(range(k) for k in caps)):
        if not all(pairs[t][h] >> j & 1 for t, (h,j) in enumerate(zip(heads, heads[1:]))):
            continue
        for start in range(n):
            p = start
            if not positions[0] >> p & 1:
                continue
            for t, h in enumerate(heads):
                if (p == h) != bool(emit[t]):
                    break
                p = moves[h][p]
                if not positions[t+1] >> p & 1:
                    break
            else:
                root |= 1 << start
                for t, (h,j) in enumerate(zip(heads, heads[1:])):
                    supported[t][h] |= 1 << j
    return supported, root


def preflight(func):
    rng = random.Random(923000)
    positives = 0
    for i in range(300):
        n = rng.randrange(3, 7)
        param = (n, rng.randrange(1,n), rng.randrange(n), rng.randrange(1,n+1))
        length = rng.randrange(2,6)
        caps = [rng.randrange(1,n+1) for _ in range(length)]
        pairs = [[rng.randrange(1 << b) for _ in range(a)] for a,b in zip(caps,caps[1:])]
        positions = [rng.randrange(1, 1 << n) if rng.random() < .5 else (1 << n)-1 for _ in range(length+1)]
        emit = [rng.randrange(2) for _ in range(length)]
        expected = literal_tiny(param, caps, pairs, emit, positions)
        assert wrapper(func, param, caps, pairs)(emit, positions) == expected
        positives += bool(expected[1])
    assert 0 < positives < 300
    return dict(cases=300, nonempty=positives)


def evaluate(func, rows, initial, local, truth):
    n, _, _, k = PARAM
    pairs = [p["chain"] for p in local]
    root = initial["root"]
    rounds = []
    begin = time.perf_counter()
    status = "ROUND_CAP"
    for _ in range(6):
        new_root = root[:]
        all_new = []
        removals = []
        for panel, (row, domain, edges) in enumerate(zip(rows, initial["domains"], pairs, strict=True)):
            caps = [n] + [k]*(len(row)-1)
            call = wrapper(func, PARAM, caps, edges)
            new = [m[:] for m in edges]
            cache = {}
            for card in range(n):
                positions = [root[card]] + [layer[card] for layer in domain[1:]]
                flags = tuple(c == card for c in row)
                signature = (flags, tuple(positions))
                if signature in cache:
                    continue
                keep, root_mask = call(flags, positions)
                cache[signature] = root_mask
                new_root[card] &= root_mask
                for t, (choices, supports) in enumerate(zip(new, keep)):
                    for h, allow in enumerate(supports):
                        removed = choices[h] & ~allow
                        if removed:
                            removals.append([panel, card, t, h, removed])
                            choices[h] &= allow
            for card in range(n):
                signature = (tuple(c == card for c in row), tuple([root[card]] + [layer[card] for layer in domain[1:]]))
                new_root[card] &= cache[signature]
            all_new.append(new)
        if truth is not None:
            for card, mask in enumerate(new_root):
                assert mask >> truth["key"].index(card) & 1
            for edges, word in zip(all_new, truth["words"], strict=True):
                assert all(edges[t][a] >> b & 1 for t,(a,b) in enumerate(zip(word, word[1:])))
        root_removed = sum(a.bit_count()-b.bit_count() for a,b in zip(root,new_root))
        rounds.append(dict(root_before=root, root_after=new_root, removed_count=sum(m.bit_count() for *_,m in removals),
                           removals=removals, root_removed=root_removed))
        root, pairs = new_root, all_new
        if not all(root) or any(not any(edge) for panel in pairs for edge in panel):
            status = "CONTRADICTION_UNCERTIFIED"
            break
        if not removals and not root_removed:
            status = "FIXED_POINT"
            break
        if time.perf_counter()-begin >= 120:
            status = "TIME_GUARD"
            break
    remaining = 0
    fixed = 0
    for row, panel in zip(rows, pairs, strict=True):
        domains = [(1 << n)-1]+[(1 << k)-1]*(len(row)-1)
        for t, edge in enumerate(panel):
            left = right = 0
            for h, choices in enumerate(edge):
                if choices:
                    left |= 1 << h
                    right |= choices
            domains[t] &= left
            domains[t+1] &= right
        remaining += sum(mask.bit_count() for mask in domains)
        fixed += sum(mask.bit_count() == 1 for mask in domains)
    return dict(status=status, rounds=rounds, root=root, pairs=pairs, fixed_heads=fixed,
                remaining_heads=remaining, seconds=time.perf_counter()-begin)


def main():
    output = HERE / "result.json"
    assert not output.exists()
    func = build()
    tiny = preflight(func)
    old, local = read(N921), read(N922)
    sources_paths = [ROOT / f"experiments/naugam_frequency_tempering/source{i}.json" for i in range(2)]
    sources = [read(p) for p in sources_paths]
    corpus = ROOT / "data/corpus.json"
    data = read(corpus)
    datasets = [source["rows"] for source in sources] + [[data["full"][n] for n in data["names"]]]
    results = []
    for i, rows in enumerate(datasets):
        assert sum(map(len, rows)) == 1036
        result = evaluate(func, rows, old["outcomes"][i], local["results"][i]["panels"], sources[i] if i<2 else None)
        results.append(result)
        print(i, result["status"], [(r["removed_count"], r["root_removed"]) for r in result["rounds"]],
              result["remaining_heads"], result["fixed_heads"], round(result["seconds"], 3), flush=True)
    paths = sources_paths + [corpus, N921, N922] + [HERE / f for f in ["PLAN.md","run.py","paths.c","paths.dll","build.json"]]
    output.write_text(json.dumps(dict(preflight=tiny, outcomes=results,
        key_hashes=[hashlib.sha256(bytes(s["key"])).hexdigest() for s in sources],
        hashes={p.relative_to(ROOT).as_posix(): sha(p) for p in paths})))


if __name__ == "__main__":
    main()
