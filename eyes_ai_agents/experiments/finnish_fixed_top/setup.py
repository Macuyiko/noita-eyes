"""Explicit small-experiment N174 copies; language/seed changes are frozen."""
import hashlib,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;BASE=P.parent/'fixed_top_iv'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    assert not (P/'copy_map.json').exists();records=[]
    names=('codec.py','engine.py','prepare.py','mechanics_receipt.py','worker.py','run.py','check.py','review.py','SEMANTICS.md')
    for name in names:
        source=BASE/name;text=source.read_text();changes=[]
        def replace(old,new):
            nonlocal text
            count=text.count(old)
            if count:text=text.replace(old,new);changes.append({'old':old,'new':new,'count':count})
        if name in ('prepare.py','check.py','worker.py'):
            for old in ('174001','174101','174300','174700','174777','174850','174860','174900'):replace(old,'182'+old[3:])
            replace('N174|joint|','N182|joint|')
        if name in ('prepare.py','check.py'):
            replace('en_letters','fi_letters');replace('en_space','fi_space');replace('48000','12000');replace('49500','13500');replace('resources/en.txt','resources/fi.txt')
            replace("resources/en.txt'","resources/fi.txt'");replace("resources'/'en.txt","resources'/'fi.txt")
        if name=='prepare.py':
            replace("P/'PROTOCOL.md',Path(__file__)","P/'PROTOCOL.md',P/'setup.py',P/'copy_map.json',P.parent/'fixed_top_iv/audit.json',Path(__file__)")
        if name in ('run.py','check.py'):replace('PASS_FIXED_TOP_PREFLIGHT','PASS_FINNISH_FIXED_TOP_PREFLIGHT')
        if name in ('check.py','review.py'):replace('PASS_FIXED_TOP_IV_AUDIT','PASS_FINNISH_FIXED_TOP_IV_AUDIT')
        target=P/name
        if changes:target.write_text(text,encoding='utf8')
        else:target.write_bytes(source.read_bytes())
        records.append({'name':name,'source_sha256':sha(source),'result_sha256':sha(target),'replacements':changes})
    out={'source':'experiments/fixed_top_iv','files':records,'setup_sha256':sha(Path(__file__))};(P/'copy_map.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'files':len(records),'modified':[r['name'] for r in records if r['replacements']],'unchanged':[r['name'] for r in records if not r['replacements']]}))
if __name__=='__main__':main()
