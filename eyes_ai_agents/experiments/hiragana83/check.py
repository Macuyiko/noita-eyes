import hashlib,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
r=json.loads((P/'result.json').read_text());cp=R/'data/corpus.json'
for key,path in [('corpus_sha256',cp),('source_sha256',P/'JIS0208.TXT'),('source_receipt_sha256',P/'source_receipt.json'),('code_sha256',P/'run.py'),('plan_sha256',P/'PLAN.md')]:assert r[key]==sha(path.read_bytes())
source=json.loads((P/'source_receipt.json').read_text());data=(P/'JIS0208.TXT').read_bytes()
assert source['url']=='https://www.unicode.org/Public/MAPPINGS/OBSOLETE/EASTASIA/JIS/JIS0208.TXT'
assert source['sha256']==sha(data) and source['bytes']==len(data) and source['status']==200
entries=[]
for sjis,jis,unicode in re.findall(rb'^0x([0-9A-Fa-f]+)\s+0x(24[0-9A-Fa-f]{2})\s+0x([0-9A-Fa-f]+)\s+#',data,re.M):
    entries.append(dict(shift_jis=int(sjis,16),jis=int(jis,16),unicode=int(unicode,16)))
assert entries==r['entries'] and len(entries)==83
assert [e['jis'] for e in entries]==list(range(0x2421,0x2474))
alphabet=''.join(bytes([0x82,0x9f+i]).decode('shift_jis') for i in range(83))
assert alphabet==r['alphabet'] and sha(alphabet.encode('utf-8'))==r['alphabet_key_sha256']
for i,e in enumerate(entries):
    assert bytes([0x82,0x9f+i])==e['shift_jis'].to_bytes(2,'big')
    assert ord(alphabet[i])==e['unicode']==0x3041+i
    assert alphabet[i].encode('shift_jis')==e['shift_jis'].to_bytes(2,'big')
full=json.loads(cp.read_text())['full'];assert sum(map(len,full.values()))==1036
def decode(row):return b''.join(bytes([0x82,0x9f+value]) for value in row).decode('shift_jis')
for name,row in full.items():
    assert r['output'][name]==dict(full=decode(row),body=decode(row[1:]))
    assert [(b-0x9f) for b in r['output'][name]['full'].encode('shift_jis')[1::2]]==row
cal=r['calibration'];assert decode(cal['codes'])==cal['phrase'] and cal['all83roundtrip']
receipt=dict(status='PASS',checker_sha256=sha(Path(__file__).read_bytes()),result_sha256=sha((P/'result.json').read_bytes()),corpus_sha256=r['corpus_sha256'],source_sha256=r['source_sha256'],alphabet_key_sha256=r['alphabet_key_sha256'],independence='Python shift_jis codec versus official mapping row; independent regex extraction and byte-pair roundtrip',scope='Exact literal lookup only, no language or cipher-family exclusion')
(P/'audit.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
