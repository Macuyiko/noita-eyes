import itertools
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def data(path):
    return json.loads(path.read_bytes())


def sha(path):
    import hashlib
    return hashlib.sha256(path.read_bytes()).hexdigest()


def iterate(state,word,maps):
    outputs = []
    for code in word:
        x,y = state
        p = maps[code]
        q = p[x]
        state = y,(p[q] if q==y else q)
        outputs.append(state[1])
    return outputs,state


def audit_repetition():
    tiny = 0
    for n in range(4,8):
        for p in itertools.permutations(range(n)):
            for a,b in itertools.permutations(range(n),2):
                outputs,_ = iterate((a,b),[0]*(2*n+1),[p])
                if b==p[a]:
                    x = b
                    expected = []
                    for _ in outputs:
                        x = p[x]
                        expected.append(x)
                    assert expected==outputs
                else:
                    x,y = a,b
                    for i in range(0,len(outputs)-1,2):
                        x,y = p[x],p[y]
                        assert outputs[i:i+2]==[x,y]
                    assert outputs[-1]==p[x]
                tiny += 1
    p = tuple(range(1,83))+(0,)
    phase = {d:iterate((0,d),[0]*166,[p])[0] for d in range(2,83)}
    length = {}
    for d,outputs in phase.items():
        even,odd = 2*(84-d),2*d+1
        which = (0,even-1) if even<odd else (1,odd-1)
        length[d] = min(even,odd)
        i,j = which
        assert all((values[i]==values[j])==(d==other) for other,values in phase.items())
    assert sorted(length.values())==list(range(4,85))
    assert sorted(length.values(),reverse=True)[17]==67
    return tiny


def main():
    result_file = HERE/"result.json"
    result = data(result_file)
    assert all(sha(ROOT/path)==digest for path,digest in result["hashes"].items())
    raw = data(ROOT/"data/corpus.json")["full"]
    expected = {(a,b) for panel,row in raw.items() for a,b in zip(row[1:-2],row[2:-1],strict=True)}
    found = set()
    following = {a:set() for a in range(83)}
    for a,mids in result["states"].items():
        a = int(a)
        for b,(panel,index) in mids.items():
            b = int(b)
            assert raw[panel][index-2:index]==[a,b]
            assert 3<=index<len(raw[panel])
            following[a].add(b)
            found.add((a,b))
    assert found==expected and len(found)==835
    assert min(map(len,following.values()))==2 and max(map(len,following.values()))==19
    assert len({tuple(row[1:3]) for row in raw.values()})==1
    root = tuple(result["root"])
    assert all(list(root)==row[1:3] and result["root_outputs"][panel]==row[3]
               for panel,row in raw.items())
    assert len(set(result["root_outputs"].values()))>1
    previous = data(HERE.parent/"landing_skip_four_cycle_completion/witnesses.json")
    prior = {p["book_sha256"]:p for mode in previous["books_by_mode"] for p in mode["books"]}
    verified = []
    for book in result["witnesses"]:
        archive = prior[book["sha256"]]
        key = archive["maps"]
        checked = set()
        for case in book["checks"]:
            code = case["code"]
            assert code not in checked
            checked.add(code)
            assert case["output_positions"]==[0,2] and case["output_length"]==3
            for raw_cell,state,prefix,outputs in zip(case["raw_cells"],case["states"],
                    case["root_prefix_words"],case["outputs"],strict=True):
                panel,index = raw_cell
                assert prefix==archive["inputs"][panel][:index-3]
                prefix_cipher,reached = iterate(root,prefix,key)
                assert prefix_cipher==raw[panel][3:index] and list(reached)==state
                suffix,_ = iterate(reached,[code]*3,key)
                assert suffix==outputs
            left,right = case["outputs"]
            assert left[0]==left[2] and right[0]!=right[2]
        assert checked==set(range(37))
        verified.append(dict(book=book["sha256"],mode=book["mode"],codes=len(checked)))
    witness = dict(status="PASS",root=list(root),older_labels=len(following),
                   middle_bounds=[min(map(len,following.values())),max(map(len,following.values()))],
                   distinct_states=len(found),checked_recurrences=audit_repetition(),books=verified,
                   hashes={p.name:sha(p) for p in (result_file,Path(__file__))})
    (HERE/"audit.json").write_text(json.dumps(witness,indent=2)+"\n",encoding="utf-8")
    print(witness["distinct_states"],witness["middle_bounds"],witness["checked_recurrences"],
          sum(b["codes"] for b in verified),result["root_outputs"])


if __name__=="__main__":
    main()
