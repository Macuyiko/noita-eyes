"""Exact two-phase palette minimization after structural screening."""

from itertools import product
import json

from run import CORPUS, HERE, P, atlas, sha


FULL_MASK = (1<<P)-1


def members(mask):
    return [i for i in range(P) if mask>>i&1]


def pop_by_phase(rows, skip, charts):
    """Index each chart's unused input sets over every panel parity split."""
    by_mask = [[] for _ in range(512)]
    for chart in charts:
        panel = []
        for row in rows:
            parity = [0,0]
            for t in range(skip+1,len(row)):
                residue = (chart[row[t]]-chart[row[t-1]])%P
                parity[t%2] |= 1<<residue
            panel.append(parity)
        subsets = [0]
        for even,odd in panel:
            subsets = [used|even for used in subsets] + [used|odd for used in subsets]
        for i, used in enumerate(subsets):
            by_mask[i].append(FULL_MASK^used)
    return by_mask


def affinities(source, target):
    for tau in target:
        slopes = range(1,P) if tau == 0 else [(-tau*pow(y,-1,P))%P for y in source if y]
        for lam in slopes:
            yield lam,tau,{(lam*x+tau)%P for x in source}


def minimum(index, lower):
    attempts = []
    for width in range(lower,P):
        missing = P-width
        comparisons = 0
        for mask in range(0,512,2):
            others = mask^511
            left = {value:i for i,value in enumerate(index[mask]) if value.bit_count() >= missing}
            right = {value:i for i,value in enumerate(index[others]) if value.bit_count() >= missing}
            for a,b in product(left,right):
                target,source = set(members(a)), members(b)
                for lam,tau,transformed in affinities(source,target):
                    comparisons += 1
                    unused = target & transformed
                    if len(unused) >= missing:
                        assert 0 in unused and tau in unused
                        attempts.append((width,comparisons))
                        return dict(width=P-len(unused),unused=sorted(unused),
                                    indexes=[left[a],right[b]], mask=mask, affine=[lam,tau],
                                    attempts=attempts)
        attempts.append((width,comparisons))
    raise AssertionError("identical charts always have palette at most 82")


def main():
    initial = HERE/"result.json"
    report = json.loads(initial.read_bytes())
    rows = list(json.loads(CORPUS.read_bytes())["full"].values())
    assert report["hashes"]["corpus"] == sha(CORPUS) and sum(map(len,rows)) == 1036
    charts,_ = atlas()
    permutation = report["renamed"]
    controls = [[permutation[x] for x in row] for row in rows]
    output = {}
    for kind, panels in (("actual",rows),("renamed",controls)):
        for skip in (0,1):
            tag = f"{kind}_{skip}"
            by_mask = pop_by_phase(panels, skip, charts)
            case = report["cases"][tag]
            assert case["passing"] == len(charts)
            lower = min(P-unseen.bit_count() for row in by_mask[::2] for unseen in row)
            assert lower == case["width"]
            output[tag] = minimum(by_mask, lower)
            print(tag, output[tag], flush=True)
    payload = dict(source_sha256=sha(HERE/"joint.py"),
                   first_pass_sha256=sha(initial), cases=output)
    (HERE/"joint.json").write_text(json.dumps(payload,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
