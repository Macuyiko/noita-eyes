"""Independent F3 row-space arithmetic using disjoint Python-integer bitsets."""

def pack(row):
    return (sum(1 << j for j, v in enumerate(row) if v == 1),
            sum(1 << j for j, v in enumerate(row) if v == 2))

def unpack(row, n):
    a, b = row
    return [((a >> j) & 1) + 2 * ((b >> j) & 1) for j in range(n)]

def add(a, b, mask):
    x, y = a; u, v = b
    z = mask ^ (x | y); w = mask ^ (u | v)
    return ((x & w) | (z & u) | (y & v),
            (y & w) | (z & v) | (x & u))

def reduce(rows, n, columns=None):
    # General Gauss-Jordan on chosen columns, directly on complete rows.
    work = list(rows); rank = 0; mask = (1 << n) - 1
    for col in (range(n) if columns is None else columns):
        bit = 1 << col
        p = next((i for i in range(rank, len(work)) if (work[i][0] | work[i][1]) & bit), None)
        if p is None: continue
        work[rank], work[p] = work[p], work[rank]
        if work[rank][1] & bit: work[rank] = work[rank][::-1]
        pivot = work[rank]
        for i, row in enumerate(work):
            if i == rank: continue
            if row[0] & bit: work[i] = add(row, pivot[::-1], mask)
            elif row[1] & bit: work[i] = add(row, pivot, mask)
        rank += 1
        if rank == len(work): break
    return work, rank

def rref(rows, n):
    work, rank = reduce(rows, n)
    return work[:rank]

def kernel(matrix, n):
    rows = rref([pack(r) for r in matrix], n)
    pivots = [((a | b) & -(a | b)).bit_length() - 1 for a, b in rows]
    result = []
    for free in range(n):
        if free in pivots: continue
        row = [0] * n; row[free] = 1
        for pivot, r in zip(pivots, rows):
            row[pivot] = -unpack(r, n)[free] % 3
        result.append(pack(row))
    return rref(result, n)

def collision(rows, n):
    signatures = [(1 << i, 0) for i in range(n)]
    for a, b in rows:
        low = (a | b) & -(a | b); p = low.bit_length() - 1
        assert a & low
        signatures[p] = (b, a ^ low)
    for i in range(n):
        for j in range(i + 1, n):
            if signatures[i] == signatures[j]: return [i, j]
    return [-1, -1]

def inside(rows, mapping, n):
    work, rank = reduce(rows, n, [j for j, dest in enumerate(mapping) if dest < 0])
    return work[rank:]

def transport(row, mapping):
    out = []
    for support in row:
        value = 0
        while support:
            bit = support & -support; j = bit.bit_length() - 1
            assert mapping[j] >= 0
            value |= 1 << mapping[j]; support ^= bit
        out.append(value)
    return tuple(out)

def closure(initial, maps):
    n = len(maps[0]); rows = rref([pack(r) for r in initial], n)
    history = [len(rows)]; pair = collision(rows, n)
    if pair[0] >= 0: return [unpack(r, n) for r in rows], history, pair
    for _ in range(n + 1):
        old = len(rows)
        for mapping in maps:
            image = [transport(row, mapping) for row in inside(rows, mapping, n)]
            rows = rref(rows + image, n); pair = collision(rows, n)
            if pair[0] >= 0:
                return [unpack(r, n) for r in rows], history + [len(rows)], pair
        history.append(len(rows))
        if old == len(rows): return [unpack(r, n) for r in rows], history, [-1, -1]
    raise AssertionError('finite rank growth')
