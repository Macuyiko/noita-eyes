import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
inventory=json.loads((HERE/'inventory.json').read_text());selection=json.loads((HERE/'selection.json').read_text());archive=Path(inventory['archive_path']).read_bytes()
assert hashlib.sha256(archive).hexdigest()==selection['archive_sha256'];out=HERE/'members';out.mkdir(exist_ok=True);receipts=[]
for i,entry in enumerate(selection['selected']):
    body=archive[entry['offset']:entry['offset']+entry['size']];target=out/f'member{i}.txt';assert not target.exists();target.write_bytes(body)
    receipts.append(dict(**entry,cache_path=str(target),sha256=sha(target)))
(HERE/'extraction.json').write_text(json.dumps(dict(selection_sha256=sha(HERE/'selection.json'),archive_sha256=selection['archive_sha256'],members=receipts,code_sha256=sha(HERE/'extract.py')),indent=2)+'\n')
for e in receipts:print(e['name'],e['size'],e['sha256'])
