import concurrent.futures,hashlib,json,urllib.request
from pathlib import Path
P=Path(__file__).resolve().parent;commit='9751313b6a68758e5f033689014514b88bf0bc7f'
paths=['src/attack/gak_attack/lymm_deck/oracle.rs','src/attack/gak_attack/lymm_deck/domain.rs','src/ciphers/keys_gak.rs']
def get(pair):
    i,path=pair;url=f'https://raw.githubusercontent.com/hansborr/noita-eye-puzzle-scratchpad/{commit}/{path}'
    with urllib.request.urlopen(url,timeout=40) as r:raw=r.read();status=r.status
    name=f'file{i}.rs.txt';(P/'source'/name).write_bytes(raw)
    return {'path':path,'url':url,'file':name,'status':status,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:objects=list(pool.map(get,enumerate(paths)))
(P/'receipt.json').write_text(json.dumps({'commit':commit,'objects':objects},indent=2)+'\n')
for o in objects:print(o['path'],o['bytes'])
