import concurrent.futures,hashlib,json,urllib.request
from pathlib import Path
P=Path(__file__).resolve().parent;r=json.loads((P/'receipt.json').read_text())
paths=['src/attack/gak_attack/generator/mod.rs','src/attack/gak_attack/solver/mod.rs',
       'src/attack/gak_attack/lymm_deck/spec.rs','src/attack/gak_attack/lymm_deck/hidden_base_local/search.rs',
       'src/attack/gak_attack/lymm_deck/recovery/mod.rs','src/attack/gak_attack/known_answer.rs']
def get(pair):
    i,path=pair;url=f"https://raw.githubusercontent.com/{r['repo']}/{r['commit']}/{path}"
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Noita-method-inspection'}),timeout=40) as response:
        body=response.read(150001);assert len(body)<=150000
        item={'url':url,'final_url':response.url,'status':response.status,'path':path,'file':f'file{i}.rs.txt','bytes':len(body),'sha256':hashlib.sha256(body).hexdigest()}
    (P/'source'/item['file']).write_bytes(body);return item
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:objects=list(pool.map(get,enumerate(paths)))
r['objects']+=objects;(P/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
for o in objects:print(o['file'],o['path'],o['bytes'])
