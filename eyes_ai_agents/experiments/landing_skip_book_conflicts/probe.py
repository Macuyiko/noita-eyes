import hashlib
import json
from pathlib import Path

from book_geometry import BookGeometry


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def main():
    corpus = ROOT/"data/corpus.json"
    geom = HERE.parent/"landing_skip_translation_states/result.json"
    historical = HERE.parent/"landing_skip_conditioned_rank/chords_audit.json"
    rows = json.loads(corpus.read_bytes())["full"]
    windows = json.loads(geom.read_bytes())["cases"][-1]["windows"]
    assert json.loads(historical.read_bytes())["cases"][-1][2]["midpoint_collision"]["422"]==[22,71]
    words = {(p,j):tuple(row[j-2:j+1]) for p,row in rows.items() for j in range(3,len(row))}
    assert len(words)==1009 and (43,71,3) in words.values()
    g = BookGeometry(rows,(words,[],list(range(83)),[(43,71,3)],{(43,71,3):0}),windows,2)
    certificate = g.certificate(())
    assert certificate["kind"]=="book"
    assert certificate["target"]==((17,54,79),(43,71,3))
    total = [0]*83
    for i,w in certificate["weights"]:
        (a,_,c),(b,_,d) = g.fixed[i]
        total[a] -= w
        total[c] += w
        total[b] += w
        total[d] -= w
    assert {k:v%83 for k,v in enumerate(total) if v%83}=={17:82,79:1,43:2,3:81}
    result = dict(status="PASS",certificate=certificate,hashes={p.relative_to(ROOT).as_posix():
        hashlib.sha256(p.read_bytes()).hexdigest() for p in [corpus,geom,historical,HERE/"PROBE.md",
                                                          HERE/"book_geometry.py",Path(__file__).resolve()]})
    (HERE/"probe.json").write_text(json.dumps(result,indent=2)+"\n",encoding="ascii")
    print(certificate)


if __name__=="__main__":
    main()
