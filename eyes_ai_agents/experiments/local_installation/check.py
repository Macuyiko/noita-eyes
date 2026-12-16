"""Independent sequential integer reader and selected-member audit; no game code."""
import hashlib,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
inv=read(HERE/'inventory.json');stored=read(HERE/'index.json');sel=read(HERE/'selection.json');ext=read(HERE/'extraction.json')
archive=Path(inv['archive_path']);assert sha(archive)==inv['archive_sha256']==sel['archive_sha256']==ext['archive_sha256']
with archive.open('rb') as stream:
    def integer():
        b=stream.read(4);assert len(b)==4;return int.from_bytes(b,'little')
    header=[integer() for _ in range(4)];assert header==[stored['version'],stored['count'],stored['header_word2'],stored['reserved']]
    entries=[]
    for index in range(header[1]):
        offset=integer();size=integer();length=integer();name=stream.read(length).decode()
        entries.append(dict(index=index,name=name,offset=offset,size=size))
    assert stream.tell()==stored['index_end'] and entries==stored['entries']
    checks=[]
    for record in ext['members']:
        entry=entries[record['index']];assert all(entry[k]==record[k] for k in entry)
        stream.seek(entry['offset']);body=stream.read(entry['size']);cache=Path(record['cache_path'])
        assert body==cache.read_bytes() and hashlib.sha256(body).hexdigest()==record['sha256']
        checks.append(dict(name=record['name'],bytes=len(body),sha256=record['sha256']))
assert ext['selection_sha256']==sha(HERE/'selection.json')
assert sel['word_pairs']==150 and len(sel['signature_matches'])==2
assert all(m['word']==149 and m['representation']=='u32_pair_le' for m in sel['signature_matches'])
source=HERE.parents[1]/'experiments/input_provenance/resources/xkeeper.php';assert sha(source)==sel['signature_source_sha256']
pairs=[(int(a,16),int(b,16)) for a,b in re.findall(r'\[\s*(0x[0-9a-f]+),\s*(0x[0-9a-f]+)\s*\]',source.read_text())];assert pairs[-1]==(140,0)
data=archive.read_bytes();independent=[]
for word,(low,high) in enumerate(pairs):
    for label,needle in [('u32_pair_le',low.to_bytes(4,'little')+high.to_bytes(4,'little')),('low_hex_text',('0x'+format(low,'x')).encode())]:
        at=0
        while at<=len(data)-len(needle):
            found=data.find(needle,at)
            if found<0:break
            names=[e['name'] for e in entries if e['offset']<=found and found+len(needle)<=e['offset']+e['size']]
            independent.append(dict(word=word,representation=label,archive_offset=found,members=names));at=found+len(needle)
assert independent==sel['signature_matches']
scripts=[Path(r['cache_path']).read_text() for r in ext['members'] if r['name'].endswith('.lua')]
assert len(scripts)==2 and any('"evil_eye"' in s and '"magic_eye_check"' in s for s in scripts)
assert any('"tripping_extreme"' in s and '"eyespot_object"' in s for s in scripts)
# Same member-binding validator must reject changed offsets, lengths and bytes.
def valid(record,body):
    e=entries[record['index']]
    return all(record[k]==e[k] for k in e) and hashlib.sha256(body).hexdigest()==record['sha256'] and len(body)==e['size']
record=ext['members'][0];body=Path(record['cache_path']).read_bytes();assert valid(record,body);negative=[]
for field in ['offset','size','body']:
    damaged=dict(record);payload=body
    if field=='body':payload=bytes([body[0]^1])+body[1:]
    else:damaged[field]+=1
    assert not valid(damaged,payload);negative.append(field)
result=dict(status='PASS',archive_index_entries=len(entries),members=checks,signature_matches=independent,signature_final_word=[140,0],negative_checks=negative,parser_preflight=read(HERE/'parser_preflight.json'),artifact_hashes={f.name:sha(f) for f in HERE.iterdir() if f.is_file() and f.name!='audit.json'},scope='Local unsigned installation plus exact read-only archive parsing. No Eyes table/construction artifact found in these fixed signatures/four members. No pristine depot/historical-build authentication, cipher exclusion or decryption.')
(HERE/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ['artifact_hashes','parser_preflight']},indent=2))
