from hashlib import sha256
import json
from pathlib import Path

from importlib.util import module_from_spec,spec_from_file_location

HERE = Path(__file__).resolve().parent
spec = spec_from_file_location("launch_assets",HERE/"run.py")
assets = module_from_spec(spec)
spec.loader.exec_module(assets)
ASSETS,parse,record,chunks,covered = (assets.ASSETS,assets.parse,assets.record,assets.chunks,assets.covered)

local = (chunks.DEPOT/"data/data.wak").read_bytes()
archive = chunks.STEAM/"depotcache/881101_4679023715009679401.manifest"
metadata, parts = record(archive.read_bytes())
ranges = chunks.coverage(local,parts)
current = (chunks.CURRENT/"data/data.wak").read_bytes()
index = {e["name"]:e for e in parse(current)["entries"]}
scores = {}
for name in ASSETS:
    entry = index[name]
    at = entry["offset"]
    blob = current[at:at+entry["size"]]
    hits = []
    found = local.find(blob)
    while found>=0:
        if covered(ranges,found,found+len(blob)):
            hits.append(found)
        found = local.find(blob,found+1)
    scores[name] = hits
result = dict(manifest_sha256=sha256(archive.read_bytes()).hexdigest(),
              local_sha256=sha256(local).hexdigest(),
              matching_ranges=ranges,chunk_count=len(parts),matches=scores,
              code_sha256=sha256(Path(__file__).read_bytes()).hexdigest())
(HERE/"july.json").write_text(json.dumps(result,indent=2)+"\n")
print("July matched chunks",len(ranges),"/",len(parts),"ranges",ranges[:5])
print(scores)
