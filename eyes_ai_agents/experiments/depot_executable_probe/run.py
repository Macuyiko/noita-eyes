from datetime import datetime, timezone
from hashlib import sha1, sha256
import json
from pathlib import Path
import re
from struct import unpack_from

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
STEAM = Path("C:/Program Files (x86)/Steam")
DEPOT = STEAM / "steamapps/content/app_881100/depot_881101"
CURRENT = Path("D:/SteamLibrary/steamapps/common/Noita")
MANIFESTS = (1707227655636660075, 2326595580679356504,
             4378454801227783404, 4679023715009679401)
SOURCE = ROOT / "experiments/installed_binary/extraction.json"
CORPUS = ROOT / "data/corpus.json"


def varint(data, offset):
    value = 0
    for shift in range(0, 70, 7):
        byte = data[offset]
        offset += 1
        value |= (byte & 127) << shift
        if byte < 128:
            return value, offset
    raise ValueError("Unterminated varint")


def fields(data):
    offset = 0
    while offset < len(data):
        tag, offset = varint(data, offset)
        number, wire = divmod(tag, 8)
        if wire == 0:
            value, offset = varint(data, offset)
        elif wire == 2:
            size, offset = varint(data, offset)
            value = data[offset:offset+size]
            assert len(value) == size
            offset += size
        else:
            raise ValueError(f"Unexpected wire type {wire}")
        yield number, value


def manifest(path, expected):
    data = path.read_bytes()
    magic, size = unpack_from("<II", data)
    assert magic == 0x71F617D0
    records = [dict(fields(value)) for number, value in fields(data[8:8+size]) if number == 1]
    magic, length = unpack_from("<II", data, 8+size)
    assert magic == 0x1F4812BE
    metadata = dict(fields(data[16+size:16+size+length]))
    assert metadata[1] == 881101 and metadata[2] == expected
    return {
        "sha256":sha256(data).hexdigest(),
        "records":len(records),
        "time":datetime.fromtimestamp(metadata[3],timezone.utc).isoformat(),
        "digests":{record[5]:record.get(2,0) for record in records if 5 in record},
    }


def offsets(data, needle):
    found = []
    position = data.find(needle)
    while position != -1:
        found.append(position)
        position = data.find(needle,position+1)
    return found


def inspect(path, manifests, words):
    data = path.read_bytes()
    digest = sha1(data).digest()
    pe_offset = unpack_from("<I",data,60)[0]
    assert data[pe_offset:pe_offset+4] == b"PE\0\0"
    timestamp = unpack_from("<I",data,pe_offset+8)[0]
    matches = []
    for lo,hi in words:
        low, high = lo.to_bytes(4,"little"),hi.to_bytes(4,"little")
        nearby = []
        for i in offsets(data, low):
            start = max(0,i-32)
            for j in offsets(data[start:i+36], high):
                if i != start+j and abs(i-start-j) <= 32:
                    nearby.append((i,start+j))
        matches.append(nearby)
    return dict(
        path=str(path), bytes=len(data), sha1=digest.hex(), sha256=sha256(data).hexdigest(),
        pe_time=datetime.fromtimestamp(timestamp,timezone.utc).isoformat(),
        manifests=[n for n,m in manifests.items() if m["digests"].get(digest) == len(data)],
        nearby=sum(bool(x) for x in matches), near_offsets=matches,
    )


def main():
    assert list(fields(b"\x08\x96\x01\x12\x02ab")) == [(1,150),(2,b"ab")]
    assert offsets(b"aaaa", b"aa") == [0,1,2]
    corpus = json.loads(CORPUS.read_bytes())["full"]
    assert sum(map(len,corpus.values())) == 1036
    tables = json.loads(SOURCE.read_bytes())["messages"]
    words = [word for table in tables for word in table["pairs"]]
    assert len(words) == 150
    manifests = {n:manifest(STEAM/"depotcache"/f"881101_{n}.manifest",n) for n in MANIFESTS}
    files = [inspect(folder/name,manifests,words) for folder in (CURRENT,DEPOT)
             for name in ("noita.exe","noita_dev.exe")]
    old = json.loads((SOURCE.parent/"scan.json").read_bytes())
    assert files[0]["nearby"] == sum(bool(m["nearby_immediate_offsets"]) for m in old["reports"][0]["matches"])
    assert len(manifests[MANIFESTS[0]]["digests"]) > 0
    for entry in files:
        print(entry["path"],entry["pe_time"],entry["manifests"],entry["nearby"],flush=True)
    paths = (CORPUS,SOURCE,SOURCE.parent/"scan.json",HERE/"PLAN.md",Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    output = dict(files=files,manifests={n:{k:v for k,v in m.items() if k != "digests"}
                                       for n,m in manifests.items()},hashes=hashes)
    (HERE/"result.json").write_text(json.dumps(output,indent=2)+"\n")


if __name__ == "__main__":
    main()
