from pathlib import Path
p=Path(__file__).resolve().parent
def bad(tag):
    return {tuple(map(int,l.split()[:3])) for l in (p/(tag+'.out')).read_text().splitlines() if l.split()[3]=='0'}
def jobs(tag,cases):
    (p/(tag+'.jobs')).write_text('\n'.join(l for l in (p/'eyes.jobs').read_text().splitlines() if tuple(map(int,l.split()[:3])) in cases))
    (p/(tag+'.in')).write_bytes((p/'eyes.in').read_bytes())
jobs('recheck_tree',bad('eyes28'))
jobs('recheck_seed',bad('seed28'))
for src in ('tree','seeded'):
    s=(p/(src+'.cpp')).read_text()
    s=s.replace('for(bool space:{false,true})','for(bool space:{true,false})').replace('+trie[a.node].depth','+(3*trie[a.node].depth)')
    (p/(src+'_alt.cpp')).write_text(s)
