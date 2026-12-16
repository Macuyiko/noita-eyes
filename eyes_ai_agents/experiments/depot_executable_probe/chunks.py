import json
from hashlib import sha1,sha256
from struct import unpack_from
from run import HERE,STEAM,CURRENT,DEPOT,MANIFESTS,varint


def wire(data):
    offset = 0
    while offset < len(data):
        tag,offset = varint(data,offset)
        number,kind = divmod(tag,8)
        if kind == 0:
            value,offset = varint(data,offset)
        else:
            if kind == 2:
                n,offset = varint(data,offset)
            else:
                assert kind == 5
                n = 4
            value = data[offset:offset+n]
            assert len(value) == n
            offset += n
        yield number,value


def mappings(data):
    _,n = unpack_from("<II",data)
    for key,value in wire(data[8:8+n]):
        assert key == 1
        record = {}
        chunks = []
        for field,item in wire(value):
            if field == 6:
                chunks.append(dict(wire(item)))
            else:
                record[field] = item
        if record.get(1,b"").lower() == b"noita.exe":
            return record,chunks


def coverage(data,chunks):
    hits = []
    for chunk in chunks:
        a = chunk.get(3,0)
        b = a + chunk[4]
        if sha1(data[a:b]).digest() == chunk[1]:
            hits.append([a,b])
    return sorted(hits)


def main():
    extract = json.loads((HERE/"extraction.json").read_bytes())
    start = extract["tables"][0]["condition"]
    end = extract["end"]
    current = (CURRENT/"noita.exe").read_bytes()
    candidate = (DEPOT/"noita.exe").read_bytes()
    output = {}
    for ident in MANIFESTS:
        path = STEAM/"depotcache"/f"881101_{ident}.manifest"
        data = path.read_bytes()
        parsed = mappings(data)
        if parsed is None:
            output[ident] = dict(named_record=False,sha256=sha256(data).hexdigest())
            continue
        record,chunks = parsed
        actual = coverage(candidate,chunks)
        matched_current = coverage(current,chunks)
        if ident == MANIFESTS[0]:
            assert len(matched_current) == len(chunks)
            assert sha1(current).digest() == record[5]
        covering = all(any(a<=x<b for a,b in actual) for x in range(start,end))
        output[ident] = dict(named_record=True,sha256=sha256(data).hexdigest(),
                             size=record[2],expected_sha1=record[5].hex(),chunks=len(chunks),
                             candidate_matching=actual,current_match_count=len(matched_current),
                             constructor_covered=covering)
        print(ident,record[2],len(chunks),len(actual),covering)
    (HERE/"chunks.json").write_text(json.dumps(output,indent=2)+"\n")


if __name__ == "__main__":
    main()
