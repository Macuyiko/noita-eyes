import ast
from hashlib import sha256
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
checker = root/"experiments/installed_binary/check.py"
canonical = root/"experiments/installed_binary/extraction.json"
source = Path("C:/Program Files (x86)/Steam/steamapps/content/app_881100/depot_881101/noita.exe")
corpus = root/"data/corpus.json"
syntax = ast.parse(checker.read_bytes())
names = {"integer","signed","relative","raw_tables","codec"}
definitions = [node for node in syntax.body if isinstance(node,ast.FunctionDef) and node.name in names]
assert {node.name for node in definitions} == names
namespace = {}
exec(compile(ast.Module(body=definitions,type_ignores=[]),str(checker),"exec"),namespace)
data = source.read_bytes()
anchor = data.index(bytes.fromhex("5c503456"))
lo,hi = anchor-512,anchor+8192
tables,end,target = namespace["raw_tables"](data,lo,hi)
expected = json.loads(canonical.read_bytes())["messages"]
eyes = json.loads(corpus.read_bytes())
assert len(tables) == len(expected) == len(eyes["names"]) == 9
for raw, current, name in zip(tables,expected,eyes["names"]):
    assert raw["pairs"] == current["pairs"]
    assert namespace["codec"](raw["pairs"])[0] == eyes["full"][name]
assert sum(len(x["pairs"]) for x in tables) == 150
bad = bytearray(data)
bad[anchor] ^= 1
changed,_,_ = namespace["raw_tables"](bytes(bad),lo,hi)
assert sum(a["pairs"]!=b["pairs"] for a,b in zip(tables,changed)) == 1
assert changed[0]["pairs"][0][0] ^ 1 == tables[0]["pairs"][0][0]
files = (checker,canonical,source,corpus,here/"EXTRACTION_PLAN.md",Path(__file__))
hashes = {str(p):sha256(p.read_bytes()).hexdigest() for p in files}
report = dict(anchor=anchor,window=[lo,hi],end=end,append=target,tables=tables,hashes=hashes)
(here/"extraction.json").write_text(json.dumps(report,indent=2)+"\n")
print("PASS: all 150 packed words and 1,036 symbols agree")
