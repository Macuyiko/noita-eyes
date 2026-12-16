from hashlib import sha1,sha256
from importlib.util import module_from_spec,spec_from_file_location
from io import BytesIO
import json
from pathlib import Path
from struct import unpack_from
import sys

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DEPOT = ROOT/"experiments/depot_executable_probe"
WAK = ROOT/"experiments/local_installation/wak_index.py"
sys.path.insert(0,str(DEPOT))

def module(name,path):
    spec = spec_from_file_location(name,path)
    handle = module_from_spec(spec)
    spec.loader.exec_module(handle)
    return handle

chunks = module("manifest_chunks",DEPOT/"chunks.py")
parse = module("wak_reader",WAK).parse
ASSETS = ("data/biome_impl/mountain/hall_background.png",
          "data/biome_impl/mountain/hall_background_gamepad_updated.png",
          "data/scripts/biomes/mountain/mountain_hall.lua",
          "data/wang_tiles/tutorial.png")


def record(data):
    _,size = unpack_from("<II",data)
    for field,value in chunks.wire(data[8:8+size]):
        assert field==1
        row = list(chunks.wire(value))
        props = dict(row)
        if props.get(1,b"").lower().replace(b"\\",b"/") == b"data/data.wak":
            return props,[dict(chunks.wire(x)) for k,x in row if k==6]
    raise ValueError("WAK record not found")


def covered(ranges,start,end):
    for a,b in ranges:
        if a<=start<b:
            start=b
            if start>=end:
                return True
    return start>=end


def main():
    assert covered([(0,3),(3,8)],2,8)
    assert not covered([(0,3),(4,8)],2,8)
    launch_wak = chunks.DEPOT/"data/data.wak"
    current_wak = chunks.CURRENT/"data/data.wak"
    launch_manifest = chunks.STEAM/"depotcache/881101_2326595580679356504.manifest"
    current_manifest = chunks.STEAM/"depotcache/881101_1707227655636660075.manifest"
    local = launch_wak.read_bytes()
    current = current_wak.read_bytes()
    ref,parts = record(launch_manifest.read_bytes())
    fresh,fresh_parts = record(current_manifest.read_bytes())
    assert sha1(current).digest()==fresh[5] and len(chunks.coverage(current,fresh_parts))==len(fresh_parts)
    ranges = chunks.coverage(local,parts)
    body = local[:ref[2]]
    whole_match = len(body)==ref[2] and sha1(body).digest()==ref[5]
    result = dict(archive_length=ref[2],local_length=len(local),whole_match=whole_match,
                  chunk_count=len(parts),matching_ranges=ranges,assets={})
    print("archive",len(local),ref[2],whole_match,len(ranges),len(parts),flush=True)
    if len(body)>=16 and covered(ranges,0,16):
        previous = parse(body)
        if covered(ranges,0,previous["index_end"]):
            current_index = parse(current)
            rows = [{r["name"]:r for r in idx["entries"]} for idx in (previous,current_index)]
            for name in ASSETS:
                if name not in rows[0]:
                    result["assets"][name] = dict(present=False)
                    continue
                left,right = (r[name] for r in rows)
                start = left["offset"]
                end = start+left["size"]
                if not covered(ranges,start,end):
                    result["assets"][name] = dict(present=True,verified=False)
                    continue
                a,b = body[start:end],current[right["offset"]:right["offset"]+right["size"]]
                asset = dict(present=True,verified=True,exact_match=a==b,
                             launch_sha256=sha256(a).hexdigest(),current_sha256=sha256(b).hexdigest())
                if name.endswith(".png") and "hall_background" in name:
                    old_img,new_img = [Image.open(BytesIO(x)).convert("RGBA") for x in (a,b)]
                    assert old_img.size==new_img.size
                    asset["lower_pixel_differences"] = [sum(x!=y for x,y in zip(
                        old_img.crop(box).getdata(),new_img.crop(box).getdata()))
                        for box in ((138,408,182,429),(183,408,218,429))]
                result["assets"][name] = asset
    corpus = ROOT/"data/corpus.json"
    assert sum(map(len,json.loads(corpus.read_bytes())["full"].values()))==1036
    paths = (launch_wak,current_wak,launch_manifest,current_manifest,DEPOT/"chunks.py",
             DEPOT/"run.py",WAK,corpus,HERE/"PLAN.md",Path(__file__))
    result["hashes"] = {str(p):sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE/"result.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result["assets"],indent=2))


if __name__ == "__main__":
    main()
