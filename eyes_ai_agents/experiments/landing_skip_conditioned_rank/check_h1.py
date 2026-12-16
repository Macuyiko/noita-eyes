import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
core = runpy.run_path(str(HERE/"check.py"))
read,sha = core["read"],core["sha"]


def main():
    path = HERE/"h1.json"
    output = read(path)
    for rel,digest in output["hashes"].items():
        assert sha(ROOT/rel)==digest
    rows = read(ROOT/"data/corpus.json")["full"]
    ties = read(HERE.parent/"suffix_ring_all_inside/result.json")["retained"]
    windows = read(HERE.parent/"landing_skip_translation_states/result.json")["cases"][-1]["windows"]
    a = read(HERE/"chords_audit.json")
    assert a["status"]=="PASS" and a["H1_new"]==[[-135],[-134],[-43]]
    old = core["old"]
    n,words,pairs,rel,base,bank,block = old["context"](rows,ties,2)
    context = n,words,pairs,rel,base+list(map(tuple,a["H1_new"])),bank,block
    inherited = read(HERE.parent/"landing_skip_hidden_modes/result.json")["target"]
    shared = [tuple(p["clause"]) for group in inherited for case in group for p in case["fresh"]]
    original = read(HERE/"result.json")["target"][0][1]
    assert original["which"]==0 and original["status"]=="UNKNOWN_TIME"
    held = [tuple(p["clause"]) for p in original["new"]]
    assertion = core["verify"](rows,ties,windows,output["outcome"],2,context,shared,held,None)
    report = dict(status="PASS",analysis=assertion,result_sha256=sha(path),
                  checker_sha256=sha(Path(__file__).resolve()))
    (HERE/"h1_audit.json").write_text(json.dumps(report,indent=2)+"\n",encoding="ascii")
    print(report)


if __name__=="__main__":
    main()
