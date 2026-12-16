from run import HERE,ROOT,load_corpus,assignment,chart_domains,BAD,encode,decode
import random,json,hashlib
def read(name):
    return [tuple(map(int,l.split())) for l in (HERE/name).read_text().splitlines()]
def write(name,rows):
    (HERE/name).write_text('\n'.join(' '.join(map(str,r)) for r in rows))
jobs={r[:3]:r[3:] for r in read('eyes.jobs')}
masks=[set(r[1:]) for r in read('masks.in')]
rows=[list(r[1:]) for r in read('eyes.in')]
assert rows==[r[1:] for r in load_corpus().values()]
scan=read('target.out')
assert len(scan)==len(jobs)*len(masks)==29704
assert {(i,s,k,m) for i,s,k,m,d in scan}=={(*key,m) for key in jobs for m in range(len(masks))}
assert all(0<=r[-1]<1027 for r in scan)
rng=random.Random(106203)
for i,s,k,m,failure in rng.sample(scan,64)+[max(scan,key=lambda x:x[-1])]:
    R=[(x+s)%83 for x in range(83)];G=jobs[i,s,k]
    flags=[[c in masks[m] for c in row] for row in rows]
    def prefix(n):
        out=[];known=[]
        for row,flag in zip(rows,flags):
            count=max(0,min(n,len(row)));out.append(row[:count]);known.append(flag[:count]);n-=count
        return chart_domains(out,known,R,G,k)[0]
    assert all(prefix(failure)) and not all(prefix(failure+1))
out=read('static28.out')
assert {r[:3] for r in out}==set(jobs) and len(out)==len(jobs)
bad={r[:3] for r in out if r[3]==0}
assert len(bad)==13 and all(r[3] in (0,-1) for r in out)
for r in read('static_plants.out'):
    i,s,k,status,nodes,depth,*key=r
    assert status==1 and sorted(key)==list(range(83))
    planted=json.loads((HERE/f'static{i}.json').read_text())
    G=read(f'static{i}.jobs')[0][3:]
    R=[(x+s)%83 for x in range(83)]
    ct=[list(row[1:]) for row in read(f'static{i}.in')]
    assert ct==[encode(planted['key'],w,R,G) for w in planted['words']]
    flags={}
    for row in ct:
        w=decode(key,row[:28],R,G,k)
        assert len(w)==28
        for c,h in zip(row,w):assert flags.setdefault(c,h==0)==(h==0)
write('recheck.jobs',[(*key,*jobs[key]) for key in sorted(bad)])
(HERE/'recheck.in').write_bytes((HERE/'eyes.in').read_bytes())
s=(HERE/'static.cpp').read_text().replace('for(bool space:{false,true})','for(bool space:{true,false})')
(HERE/'recheck.cpp').write_text(s)
print(sorted(bad))
