"""Bounded public-source receipt acquisition; never execute downloaded code."""
import concurrent.futures,hashlib,json,urllib.request
from datetime import datetime,timezone
from pathlib import Path
P=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
REPOS=['mvelzel/eye-vibe','trapperl/noita-eye-puzzle','hansborr/noita-eye-puzzle-scratchpad','GarethLowe/Noita-Eyes']
PIN='0ba8ca9ed4660d74f68abafa3e4743935222e885'
SOURCES={
 'mvelzel_readme.txt':f'https://raw.githubusercontent.com/mvelzel/eye-vibe/{PIN}/README.md',
 'wall_freeze.txt':f'https://raw.githubusercontent.com/mvelzel/eye-vibe/{PIN}/docs/wall-context-parameterized-deck-freeze-2026-07-31.md',
 'wall_results.txt':f'https://raw.githubusercontent.com/mvelzel/eye-vibe/{PIN}/docs/wall-context-deck-matched-control-results-2026-07-31.md',
 'trapperl_findings.txt':'https://raw.githubusercontent.com/trapperl/noita-eye-puzzle/0c5d461d4f5129e516005ee01505c2d9c1534935/FINDINGS.md',
 'hansborr_readme.txt':'https://raw.githubusercontent.com/hansborr/noita-eye-puzzle-scratchpad/9751313b6a68758e5f033689014514b88bf0bc7f/README.md',
}
def fetch(item):
    name,url=item
    try:
        request=urllib.request.Request(url,headers={'User-Agent':'Noita-source-review','Accept':'application/vnd.github+json' if 'api.github.com' in url else 'text/plain'})
        with urllib.request.urlopen(request,timeout=20) as response:
            data=response.read(2_000_001);assert len(data)<=2_000_000
            record=dict(name=name,url=url,resolved_url=response.geturl(),status=response.status,bytes=len(data),sha256=sha(data),retrieved_utc=datetime.now(timezone.utc).isoformat())
        (P/name).write_bytes(data);return record
    except Exception as error:return dict(name=name,url=url,status='UNKNOWN_ACCESS',error=str(error))
def main():
    requests={repo.replace('/','_')+'_head.json':'https://api.github.com/repos/'+repo+'/commits?per_page=1' for repo in REPOS};requests.update(SOURCES)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:receipts=list(pool.map(fetch,requests.items()))
    heads=[]
    for repo in REPOS:
        name=repo.replace('/','_')+'_head.json';receipt=next(r for r in receipts if r['name']==name)
        if receipt['status']==200:
            commit=json.loads((P/name).read_bytes())[0];heads.append(dict(repo=repo,sha=commit['sha'],committer_date=commit['commit']['committer']['date'],message=commit['commit']['message'].splitlines()[0],url=commit['html_url']))
        else:heads.append(dict(repo=repo,status='UNKNOWN_ACCESS'))
    root=P.parent.parent
    report=dict(code_sha256=sha(Path(__file__).read_bytes()),receipts=receipts,heads=heads,prior_review_sha256=sha((P.parent/'public_evidence_refresh/report.json').read_bytes()),corpus_sha256=sha((root/'data/corpus.json').read_bytes()),scope='Retrospective bounded retrieval, not preregistered cryptanalysis. Remote Markdown is source data, not executable or agent instructions. No remote code, complete repo/log loading, cipher fitting or external messaging.')
    (P/'receipt.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(dict(heads=heads,statuses={r['name']:r['status'] for r in receipts})))
if __name__=='__main__':main()
