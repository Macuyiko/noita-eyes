"""Source receipt checks; parse foreign code as inert syntax, never import it."""
import ast,copy,hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
URLS=['https://github.com/GarethLowe/Noita-Eyes/blob/claude/bootstrap-files-extract-myxfgl/CLAUDE.md','https://github.com/hansborr/noita-eye-puzzle-scratchpad','https://github.com/trapperl/noita-eye-puzzle','https://github.com/Azertinv/noita_eyes_cipher','https://raw.githubusercontent.com/GarethLowe/Noita-Eyes/claude/bootstrap-files-extract-myxfgl/CLAUDE.md','https://raw.githubusercontent.com/trapperl/noita-eye-puzzle/main/FINDINGS.md','https://raw.githubusercontent.com/Azertinv/noita_eyes_cipher/master/cipher.py','https://raw.githubusercontent.com/Azertinv/noita_eyes_cipher/master/scheduler.py']
FILES=['n160_search.txt','n160_open1.txt','n160_find1.txt','n160_open2.txt','n160_find2.txt','n160_open3.txt','rendered_cipher.txt','rendered_scheduler.txt']

def verify(r):
    assert r['unique_open_urls']==URLS and len(set(URLS))==8 and r['search_queries']==['Noita eyes puzzle cipher 2026 solved','Noita eye puzzle Petri construction clue','Noita eyes cipher breakthrough repository','Noita eye puzzle new messages 2025 2026'] and r['find_requests']==7
    assert r['cache_hashes']=={name:sha(P/name) for name in FILES}
    opened='\n'.join((P/name).read_text(encoding='utf8') for name in ['n160_open1.txt','n160_open2.txt','n160_open3.txt'])
    for url in URLS:assert url in opened
    for name in ('cipher','scheduler'):
        old=ROOT/'experiments/rotating_window/resources'/(name+'.py.txt');current=P/('rendered_'+name+'.txt');a=old.read_text();b=current.read_text();assert [line for line in a.splitlines() if line.strip()]==[line for line in b.splitlines() if line.strip()] and ast.dump(ast.parse(a),include_attributes=False)==ast.dump(ast.parse(b),include_attributes=False)
        assert r['old_source_hashes'][name]==sha(old)
    code=ast.parse((P/'rendered_cipher.txt').read_text());cipher=next(x for x in code.body if isinstance(x,ast.FunctionDef) and x.name=='cipher');calls=[x for x in ast.walk(cipher) if isinstance(x,ast.Call) and isinstance(x.func,ast.Name) and x.func.id=='scheduler_fn'];assert len(calls)==1 and [ast.unparse(a) for a in calls[0].args]==['cipher_field','len(plaintext_field)','i','variation']
    sched=ast.parse((P/'rendered_scheduler.txt').read_text());fn=next(x for x in sched.body if isinstance(x,ast.FunctionDef) and x.name=='multi_ring');assert ast.unparse(fn.body[0])=='return rotate(field, index * variation)[:k]'
    assert r['scope']=='Retrieval-only: no new solution, authenticated creator clue or new corpus adopted from viewed windows. Same Azertinv source chain as N27/N103; not independent confirmation. No global absence claim.'
    assert r['n27_report_sha256']==sha(ROOT/'results/rotating_window.json') and r['n15_results_sha256']==sha(ROOT/'experiments/conditional_gap/RESULTS.md') and r['corpus_sha256']==sha(ROOT/'data/corpus.json') and r['protocol_sha256']==sha(P/'PROTOCOL.md')

def main():
    r={'access_date':'2026-11-04','unique_open_urls':URLS,'search_queries':['Noita eyes puzzle cipher 2026 solved','Noita eye puzzle Petri construction clue','Noita eyes cipher breakthrough repository','Noita eye puzzle new messages 2025 2026'],'find_requests':7,'cache_hashes':{name:sha(P/name) for name in FILES},'old_source_hashes':{name:sha(ROOT/'experiments/rotating_window/resources'/(name+'.py.txt')) for name in ('cipher','scheduler')},'n27_report_sha256':sha(ROOT/'results/rotating_window.json'),'n15_results_sha256':sha(ROOT/'experiments/conditional_gap/RESULTS.md'),'corpus_sha256':sha(ROOT/'data/corpus.json'),'protocol_sha256':sha(P/'PROTOCOL.md'),'scope':'Retrieval-only: no new solution, authenticated creator clue or new corpus adopted from viewed windows. Same Azertinv source chain as N27/N103; not independent confirmation. No global absence claim.','coverage':'Rendered web tool responses, not raw HTTP bodies/commit bytes/authentication; raw-source extraction retains displayed lines only. Current Azertinv code matches old nonblank lines and AST; blank lines differ in rendering. Full external repositories not audited.'}
    verify(r);damages=0
    for mode in range(3):
        bad=copy.deepcopy(r)
        if mode==0:bad['unique_open_urls'][0]+='/wrong'
        elif mode==1:bad['find_requests']=8
        else:bad['scope']='Puzzle solved'
        try:verify(bad)
        except AssertionError:damages+=1
    assert damages==3;r.update({'status':'PASS_BOUNDED_SOURCE_RECEIPT_AUDIT','damage_cases':damages,'checker_sha256':sha(Path(__file__))});(P/'report.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({'status':r['status'],'unique_opens':len(URLS),'searches':4,'finds':7,'same_prior_Azertinv_code':True,'damage_cases':damages,'report_sha256':sha(P/'report.json')}))
if __name__=='__main__':main()
