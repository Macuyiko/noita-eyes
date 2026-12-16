import gzip,hashlib,itertools,json
from pathlib import Path
from solve import solve,phases
P=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def partitions(n):
    def rec(v,groups):
        if v==n:yield groups;return
        for i in range(len(groups)):yield from rec(v+1,groups[:i]+[groups[i]+[v]]+groups[i+1:])
        yield from rec(v+1,groups+[[v]])
    yield from rec(0,[])
def oracle_valid(rows,pool):
    # Independent equal-occurrence block-index predicate, no segmentation helper.
    L=len(pool)
    for row in rows:
        stream=[v for v in row if v in pool];possible=False
        for t in range(L):
            last={};ok=True
            for i,v in enumerate(stream):
                block=(i-t)//L
                if last.get(v)==block:ok=False;break
                last[v]=block
            if ok:possible=True;break
        if not possible:return False
    return True
def main():
    assert not (P/'report.json').exists();s=json.loads((P/'inputs.json').read_text());assert s['solver_sha256']==sha(P/'solve.py');tiny=[]
    for c in s['tiny']:
        r=solve(c['rows'],c['n'],c['cap'],s['limits']);count=sum(len(ps)<=c['cap'] and all(oracle_valid(c['rows'],set(p)) for p in ps) for ps in partitions(c['n']));assert r['status']!='UNKNOWN' and (r['status']=='SAT')==bool(count);tiny.append({'oracle_count':count,'result':r})
    (P/'preflight.json').write_text(json.dumps({'cases':tiny,'inputs_sha256':sha(P/'inputs.json'),'producer_sha256':sha(Path(__file__))},indent=2)+'\n');print('Preflight PASS',len(tiny),flush=True);records=[]
    def case(name,full,h):
        prefix=[row[h:2*len(row)//3] for row in full];r=solve(prefix,83,s['cap'],s['limits']);r.update(name=name,h=h,prefix_rows=prefix,inputs_sha256=sha(P/'inputs.json'),solver_sha256=s['solver_sha256'],producer_sha256=sha(Path(__file__)));path=P/(name+'.json.gz');assert not path.exists()
        with gzip.GzipFile(str(path),'wb',mtime=0) as f:f.write((json.dumps(r,separators=(',',':'))+'\n').encode())
        receipt={k:r[k] for k in ('name','h','status','states','queries','new_predicates','seconds')};receipt.update(closed_nodes=len(r['nodes']),artifact={'path':path.name,'sha256':sha(path)});records.append(receipt);print(json.dumps(receipt),flush=True);return r
    gate=True
    for p in s['plants']:
        r=case(p['name'],p['rows'],p['h'])
        if r['status']!='SAT':gate=False;break
    if gate:
        for h in (0,1):
            for d in s['datasets']:case(d['name']+'_h'+str(h),d['rows'],h)
    out={'records':records,'gate_passed':gate,'inputs_sha256':sha(P/'inputs.json'),'preflight_sha256':sha(P/'preflight.json'),'producer_sha256':sha(Path(__file__)),'unrun_actual_control_cases':[] if gate else [d['name']+'_h'+str(h) for h in (0,1) for d in s['datasets']],'unrun_plants':[p['name'] for p in s['plants'][sum(x['name'].startswith('plant') for x in records):]]};(P/'report.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
