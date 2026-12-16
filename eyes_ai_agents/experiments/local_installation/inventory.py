import hashlib,json,re
from pathlib import Path
from wak_index import parse
HERE=Path(__file__).resolve().parent;INSTALL=Path('D:/SteamLibrary/steamapps/common/Noita');ARCHIVE=INSTALL/'data/data.wak'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert json.loads((HERE/'parser_preflight.json').read_text())['status']=='PASS'
data=ARCHIVE.read_bytes();index=parse(data);manifest=Path('D:/SteamLibrary/steamapps/appmanifest_881100.acf');text=manifest.read_text()
metadata={key:re.search(r'"'+key+r'"\s+"([^"\n]+)"',text).group(1) for key in ['appid','name','installdir','buildid']}
assert metadata['name']=='Noita';metadata.update(version_hash=(INSTALL/'_version_hash.txt').read_text().strip(),branch=(INSTALL/'_branch.txt').read_text().strip(),depot_manifest=re.search(r'"manifest"\s+"(\d+)"',text).group(1))
candidates=[entry for entry in index['entries'] if any(term in entry['name'].lower() for term in ['eye','secret','puzzle','symbol'])]
result=dict(archive_path=str(ARCHIVE),archive_bytes=len(data),archive_sha256=sha(ARCHIVE),local_metadata=metadata,manifest_sha256=sha(manifest),index_header={k:v for k,v in index.items() if k!='entries'},candidates=candidates,parser_preflight_sha256=sha(HERE/'parser_preflight.json'),code={f:sha(HERE/f) for f in ['PROTOCOL.md','wak_index.py','parser_preflight.py','inventory.py']},meaning='Local unsigned installation metadata, not pristine Steam/original-build authentication; member bodies not yet inspected.')
(HERE/'index.json').write_text(json.dumps(index,indent=2)+'\n');(HERE/'inventory.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k not in ['code']},indent=2))
