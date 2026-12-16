"""Pinned word signatures plus two name-selected building scripts; no execution."""
import hashlib,json,re,struct
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
inventory=json.loads((HERE/'inventory.json').read_text());index=json.loads((HERE/'index.json').read_text())
archive=Path(inventory['archive_path']).read_bytes();assert hashlib.sha256(archive).hexdigest()==inventory['archive_sha256']
source=ROOT/'experiments/input_provenance/resources/xkeeper.php';pairs=[(int(a,16),int(b,16)) for a,b in re.findall(r'\[\s*(0x[0-9a-f]+),\s*(0x[0-9a-f]+)\s*\]',source.read_text())];assert len(pairs)==150
matches=[]
for word,(lo,hi) in enumerate(pairs):
    for label,signature in [('u32_pair_le',struct.pack('<2I',lo,hi)),('low_hex_text',f'0x{lo:x}'.encode())]:
        at=0
        while True:
            at=archive.find(signature,at)
            if at<0:break
            members=[e['name'] for e in index['entries'] if e['offset']<=at and at+len(signature)<=e['offset']+e['size']]
            matches.append(dict(word=word,representation=label,archive_offset=at,members=members));at+=len(signature)
selected_names=sorted({n for m in matches for n in m['members']}|{'data/scripts/buildings/eyespot_check.lua','data/scripts/buildings/eye_check.lua'})
assert len(selected_names)<=20
selected=[next(e for e in index['entries'] if e['name']==n) for n in selected_names]
result=dict(archive_sha256=inventory['archive_sha256'],signature_source_sha256=sha(source),word_pairs=150,representations=['u32_pair_le','low_hex_text'],signature_matches=matches,selected=selected,meaning='Selection before member-body inspection. Word/signature matches are provenance candidates, not a decryption or authenticity proof.',code_sha256=sha(HERE/'select.py'))
(HERE/'selection.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
