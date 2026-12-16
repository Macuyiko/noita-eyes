import itertools,json,hashlib,subprocess
from pathlib import Path
P=Path(__file__)
C=P.parents[1]/'data/corpus.json'
D=json.loads(C.read_bytes())['full']
names=['W4','E2','W2','W3','E3','E4','E5','E1','W1']
events=[None,('W4',3,'E1'),('W4',6,'W2'),('W4',6,'W3'),('W4',10,'E3'),('W4',21,'E4'),('W4',21,'E5'),('E2',25,'E1'),('E2',25,'W1')]
def build(d):
    lines=[str(len(names))]
    for k,e in zip(names,events):
        start=e[1]+1 if e else 1
        line=[(d[k][t],t,1) for t in range(start,len(d[k]))]
        if e:line.append((d[e[2]][start-1],start,0))
        for f in events[1:]:
            if k==f[0]:line.append((d[f[2]][f[1]],f[1],2))
        lines.append(str(len(line))+' '+' '.join(str(x) for a in line for x in a))
    return ('\n'.join(lines)+'\n').encode()
def search(d):
    out=subprocess.check_output([P.parents[1]/'tmp/branch_min.exe'],input=build(d))
    return [list(map(int,l.split()))for l in out.splitlines()]
if __name__=='__main__':
    r=search(D)
    print(len(r))
    if r:P.with_suffix('.txt').write_text(json.dumps(r))
