import hashlib
import json
from pathlib import Path
from stutter_opening_layouts import CORPUS,ROWS,mark
from stutter_start_phases import REC

HERE=Path(__file__).parent
src=HERE/'stutter_start_phases.json'
r=next(r for r in json.loads(src.read_bytes())['records'] if r['status']=='YES' and r['stop']==25)
q={int(c):z for c,z in r['q'].items()}
hs={int(h):b for h,b in r['heads'].items()}
a,D,_=REC['case']
d=-D*pow(a,25,83)%83
marks=(0,0,0)
for h,b in hs.items():marks=mark(marks,h,b,a,d)
phases={}
words={}
for n,row in ROWS.items():
    k=r['start']
    words[n]=[]
    for t,c in enumerate(row[1:25],1):
        h=(pow(a,t-1,83)*q[c]+k)%83
        words[n].append(h)
        k=(a*k+d*hs[h])%83
    phases[n]=k


def test(panels,stop):
    def visit(t,i,ks,state):
        if t==stop:return True
        n=panels[i]
        h=(pow(a,t-1,83)*q[ROWS[n][t]]+ks[i])%83
        for b in (0,1):
            ext=mark(state,h,b,a,d)
            if ext is None:continue
            nxt=ks.copy()
            nxt[i]=(a*ks[i]+d*b)%83
            if visit(t+(i+1==len(panels)),(i+1)%len(panels),nxt,ext):return True
        return False
    return visit(25,0,[phases[n] for n in panels],marks)


# Keep only read assignments actually needed by the nine opening paths and fork.
needed=set(h for word in words.values() for h in word)
for n,length in [('W1',4),('E1',4),('E2',9)]:
    k=phases[n]
    for t in range(25,25+length):
        h=(pow(a,t-1,83)*q[ROWS[n][t]]+k)%83
        needed.add(h)
        k=(a*k+d*hs[h])%83
marks=(0,0,0)
for h in sorted(needed):marks=mark(marks,h,hs[h],a,d)
out={}
for names in [[n] for n in ROWS]+[list(ROWS)]:
    first=next((stop-1 for stop in range(26,42) if not test(names,stop)),None)
    out[','.join(names)]=first
print(out)
Path(__file__).with_suffix('.json').write_text(json.dumps(dict(essential_heads=len(needed),stored_heads=len(hs),first_impossible=out,range='raw25:41, null means passes through raw40',opening_heads=words,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,CORPUS,Path(__file__),HERE/'stutter_opening_backward.py')})))

