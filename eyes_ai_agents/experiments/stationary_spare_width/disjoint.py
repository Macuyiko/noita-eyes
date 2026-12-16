from audit import conflict,edges,literal_tokens
from check import HERE,load_corpus
from ties import spec
import json
report={}
for begin in (0,1):
    rows={k:r[begin:] for k,r in load_corpus().items()}
    for h in range(83):
        if h in [r[0] for r in rows.values()]:continue
        E=edges(literal_tokens(rows,h),spec,begin,1);groups=[]
        while w:=conflict(E):
            cells={(label,t) for path in w[1:] for x,y,d,label,t in path}
            groups.append(w)
            E=[e for e in E if e[3] not in cells]
        report[f'{begin}/{h}']=groups
    counts=[len(v) for k,v in report.items() if k.startswith(str(begin)+'/')]
    print(begin,min(counts),max(counts))
(HERE/'disjoint.json').write_text(json.dumps(report,separators=(',',':')))
