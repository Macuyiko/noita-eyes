from hashlib import sha1,sha256
from importlib.util import module_from_spec,spec_from_file_location
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PLAN = HERE/"PLAN.md"
WAK = ROOT/"experiments/local_installation/wak_index.py"
PROVENANCE = ROOT/"experiments/launch_tutorial_assets/result.json"
PREVIOUS = ROOT/"experiments/wand_name_table"
PATHS = ("gun_procedural.lua","gun_procedural_better.lua","gun_utilities.lua")


def names(text):
    body = re.search(r"\bgun_names\s*=\s*\{([^}]*)\}",text)
    if body is None:
        return None
    token = r"\s*'([^'\\\r\n]*)'\s*(?:,|$)"
    values = []
    rest = body.group(1).strip()
    while rest:
        match = re.match(token,rest)
        if not match:
            raise ValueError("Nonliteral wand list")
        values.append(match.group(1))
        rest = rest[match.end():].strip()
    return values


def main():
    assert names("local gun_names={'X','Y',}") == ["X","Y"]
    try:
        names("local gun_names={'X',foo()}")
    except ValueError:
        pass
    else:
        raise AssertionError("Nonliteral control accepted")
    spec = spec_from_file_location("wak",WAK)
    wak = module_from_spec(spec)
    spec.loader.exec_module(wak)
    prior = json.loads(PROVENANCE.read_bytes())
    paths = [Path(path) for path in prior["hashes"] if path.endswith("data.wak")]
    launch,current = [p.read_bytes() for p in paths]
    launch = launch[:prior["archive_length"]]
    manifest = next(Path(p) for p in prior["hashes"] if p.endswith("2326595580679356504.manifest"))
    assert sha1(launch).digest() in manifest.read_bytes()
    for path in paths:
        assert sha256(path.read_bytes()).hexdigest()==prior["hashes"][str(path)]
    indexes = [{e["name"]:e for e in wak.parse(blob)["entries"]} for blob in (launch,current)]
    output = {}
    for file in PATHS:
        path = "data/scripts/gun/procedural/"+file
        rows = []
        for blob,index in zip((launch,current),indexes):
            if path not in index:
                rows.append(None)
                continue
            member = index[path]
            begin,end = member["offset"],member["offset"]+member["size"]
            source = blob[begin:end]
            values = names(source.decode("utf-8-sig"))
            ranks = sorted(range(len(values)),key=lambda i:values[i].casefold()) if values else None
            rows.append(dict(member_sha256=sha256(source).hexdigest(),names=values,ranks=ranks,
                             archive_span=[begin,end]))
        output[path] = rows
        print(file,[len(x["names"]) if x and x["names"] else None for x in rows],
              "identical list",all(rows) and rows[0]["names"]==rows[1]["names"],
              "identical member",all(rows) and rows[0]["member_sha256"]==rows[1]["member_sha256"])
    corpus = ROOT/"data/corpus.json"
    assert sum(map(len,json.loads(corpus.read_bytes())["full"].values()))==1036
    inputs = (corpus,PLAN,WAK,PROVENANCE,manifest,Path(__file__),*paths)
    hashes = {str(p):sha256(p.read_bytes()).hexdigest() for p in inputs}
    (HERE/"result.json").write_text(json.dumps(dict(members=output,hashes=hashes),indent=2)+"\n")


if __name__ == "__main__":
    main()
