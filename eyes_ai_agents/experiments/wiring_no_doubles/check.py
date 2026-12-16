from physical import *
from collections import Counter
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def main():
    group,ids,chart,image,orb=setup()
    a,b,chart2=[list(map(int,row.split())) for row in (HERE/'witness61').read_text().splitlines()]
    assert chart==chart2 and len(set(chart))==83
    for p,m in zip([a,b],getmaps()[:2]):
        assert {action(p,v) for v in chart}==set(chart)
        for x,y in m:assert action(p,chart[x])==chart[y]
    assert all(y>1 for y in Counter(orb).values())
    rule,planted,words=[json.loads((HERE/'plant.json').read_text())[k] for k in ('rule','rows','words')]
    R=rule['read'];cl=[rule['mask']>>o&1 for o in orb]
    assert len(set(R))==37 and len({orb[x] for x in R})==5
    for x,y in itertools.product(R,repeat=2):
        assert x!=image[rule['moves'][cl[x]]][y]
    assert len(set(sum(planted,[])))==83
    for row,truth in zip(planted,words):
        state=list(range(8));word=[]
        for y in row:
            x=chart.index(action(inverse(state),chart[y]));word.append(x)
            move=group[rule['moves'][cl[x]]];state=[state[i] for i in move]
        assert word==truth
    hits=(HERE/'plant.hits').read_text().split()
    assert list(map(int,hits))==[rule['mask'],*rule['moves'],37] and not (HERE/'actual.hits').read_text().strip()
    for tag in ['actual','plant']:
        assert (HERE/(tag+'.status')).read_text()==(HERE/(tag+'.audit')).read_text()
    longest=(HERE/'actual.long').read_text().splitlines();mode=int(longest[0])
    ps=[list(map(int,row.split())) for row in longest[1:]]
    data=json.loads((ROOT/'data/corpus.json').read_text())
    assert sum(map(len,data['full'].values()))==1036
    z=list(range(8));known={}
    for t,y in enumerate(data['full']['E1'][:46]):
        x=chart.index(action(inverse(z),chart[y]));known.setdefault(x,t)
        p=ps[mode>>orb[x]&1];z=[z[i] for i in p]
        conflict=[(c,d) for c in known for d in known if chart[c]==action(ps[mode>>orb[c]&1],chart[d])]
        assert bool(conflict)==(t==45)
    c,d=conflict[0]
    rec=dict(group_size=len(group),orbits=sorted(Counter(orb).values()),tested=sum(int(r.split()[1]) for r in (HERE/'actual.status').read_text().splitlines()),longest_prefix_conflict=dict(mask=mode,moves=ps,input_byte_pair=[chart[c],chart[d]],raw_E1=[known[c],known[d]]),control_key_sha256=hashlib.sha256(bytes(R+rule['moves']+[rule['mask']])).hexdigest(),corpus_sha256=sha(ROOT/'data/corpus.json'),files={f:sha(HERE/f) for f in ['witness61','prepare.py','search.cpp','physical.py','corpus.cpp','audit.cpp','local.py','local.json','actual.status','plant.status','actual.audit','plant.audit','actual.long','plant.json','check.py']})
    (HERE/'result.json').write_text(json.dumps(rec,indent=2));print(rec['tested'],rec['orbits'],rec['longest_prefix_conflict'])
if __name__=='__main__':main()
