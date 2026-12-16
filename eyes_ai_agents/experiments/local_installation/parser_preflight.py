import json,random,struct,hashlib
from pathlib import Path
from wak_index import parse
HERE=Path(__file__).resolve().parent
rng=random.Random(114001);negatives=0
for case in range(256):
    sources=[(f'data/test_{i}.bin',rng.randbytes(rng.randrange(1,129))) for i in range(rng.randrange(1,9))]
    end=16+sum(12+len(name.encode()) for name,_ in sources);offset=end;records=[];bodies=[]
    for name,body in sources:
        records.append(struct.pack('<3I',offset,len(body),len(name))+name.encode());bodies.append(body+b'\0');offset+=len(body)+1
    archive=struct.pack('<4I',0,len(sources),end,0)+b''.join(records)+b''.join(bodies)
    actual=parse(archive)
    assert actual['count']==len(sources) and actual['index_end']==end
    for entry,(name,body) in zip(actual['entries'],sources):
        assert entry['name']==name and archive[entry['offset']:entry['offset']+entry['size']]==body
    # Truncate the actual final payload (not merely its optional separator).
    bads=[archive[:-2],archive[:16],archive[:16]+struct.pack('<I',len(archive)+1)+archive[20:]]
    for bad in bads:
        try:parse(bad)
        except (ValueError,UnicodeError):negatives+=1
        else:raise AssertionError('Accepted malformed archive')
result=dict(status='PASS',generated_archives=256,negative_archives=negatives,code_sha256=hashlib.sha256((HERE/'wak_index.py').read_bytes()).hexdigest(),scope='Own generated version0 containers; no actual member contents inspected before this check.')
(HERE/'parser_preflight.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
