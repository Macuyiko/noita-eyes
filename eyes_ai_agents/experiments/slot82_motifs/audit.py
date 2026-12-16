from hashlib import sha256
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
motifs = json.loads((here/"result.json").read_bytes())
extension = json.loads((here/"extension.json").read_bytes())
for receipt in (motifs,extension):
    for name,digest in receipt["hashes"].items():
        assert sha256((root/name).read_bytes()).hexdigest()==digest
rows = json.loads((root/"data/corpus.json").read_bytes())["full"]


def encode(initial,reads):
    left = initial.copy()
    right = list(range(83))
    result = []
    for r in reads:
        pos = right.index(r)
        result.append(left[pos])
        left = left[pos:]+left[:pos]
        left.insert(41,left.pop(1))
        right = right[pos+1:]+right[:pos+1]
        right.append(right.pop(2))
    return result,left,right


def verify_spacing(reads):
    sites = sorted(set(reads))
    assert len(sites)==1 or all((b-a)%83>=4 for a,b in zip(sites,sites[1:]+sites[:1]))
    return len(sites)


for case in motifs["cases"]:
    assert case["status"]=="SAT"
    verify_spacing(case["reads"])
    encoded,_,_ = encode(list(range(83)),case["reads"])
    for panel,lo,hi in case["locations"]:
        observed = rows[panel][lo:hi]
        assert all((a==b)==(x==y) for i,(a,x) in enumerate(zip(encoded,observed))
                   for b,y in zip(encoded[i+1:],observed[i+1:]))
plant = json.loads((root/"experiments/chaocipher_slot82_exact/result.json").read_bytes())["plant_row"]
for label,row in (("plant",plant),("interior",rows["W1"][20:])):
    case = extension["results"][label]
    assert case["status"]=="SAT"
    count = verify_spacing(case["reads"])
    initial = case["key"]
    assert sorted(initial)==list(range(83))
    observed,left,right = encode(initial,case["reads"])
    assert observed==row[:case["fit"]]
    assert case["flank"]==0 and right[left.index(row[case["fit"]])] not in case["active"]
    print(label,"literal fit",len(observed),"active",count,"flank",case["flank"])
print("PASS: all141 motif witnesses and both frozen local keys")
