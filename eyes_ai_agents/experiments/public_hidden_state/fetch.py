import concurrent.futures,hashlib,json,urllib.request
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];COMMIT='9751313b6a68758e5f033689014514b88bf0bc7f';REPO='hansborr/noita-eye-puzzle-scratchpad'
paths=['src/attack/gak_attack/hidden_state.rs','src/attack/gak_attack/hidden_state_solver/mod.rs']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def fetch(item):
    i,path=item;url=f'https://raw.githubusercontent.com/{REPO}/{COMMIT}/{path}';request=urllib.request.Request(url,headers={'User-Agent':'Eyes-local-readonly-audit'})
    with urllib.request.urlopen(request,timeout=30) as response:raw=response.read();status=response.status;final=response.url
    p=P/'source'/f'file{i}.rs.txt';assert not p.exists();p.write_bytes(raw);return {'path':path,'url':url,'final_url':final,'status':status,'file':p.name,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'git_blob_sha1':hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()}
def main():
    tree=ROOT/'experiments/public_gctak_method/source/tree.json';entries={x['path']:x for x in json.loads(tree.read_text())['tree']};corpus=ROOT/'data/corpus.json';assert sum(map(len,json.loads(corpus.read_text())['full'].values()))==1036
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:objects=list(pool.map(fetch,enumerate(paths)))
    for o in objects:assert o['status']==200 and o['bytes']==entries[o['path']]['size'] and o['git_blob_sha1']==entries[o['path']]['sha']
    r={'repo':REPO,'commit':COMMIT,'hashes':{str(p.relative_to(ROOT)):sha(p) for p in [tree,corpus,P/'PLAN.md',Path(__file__)]},'objects':objects};(P/'receipt.json').write_text(json.dumps(r,indent=2)+'\n');print([(o['path'],o['bytes']) for o in objects])
if __name__=='__main__':main()
