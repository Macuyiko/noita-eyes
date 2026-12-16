"""Independent raw-row geometry and prefix verification; no producer import."""
import itertools
import json
import re
from hashlib import sha256
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return sha256(p.read_bytes()).hexdigest()
def main():
    d=json.loads((HERE/'result.json').read_bytes())
    for name,h in d['hashes'].items():assert sha(ROOT/name)==h
    rows={};name=None
    for line in (ROOT/'data/raw/messages.txt').read_text(encoding='utf-8').splitlines():
        m=re.fullmatch(r'Message \d+ \((East|West) (\d+)\)',line.strip())
        if m:name=m[1][0]+m[2];rows[name]=[]
        elif not line.strip():name=None
        elif name:assert re.fullmatch('[0-4]+5',line.strip());rows[name].append(line.strip()[:-1])
    corpus=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,corpus.values()))==1036
    coordinates={};neighbor={}
    for n,rs in rows.items():
        values=[];xyz=[];strips=[]
        for r in range(0,len(rs),2):
            a,b=rs[r:r+2];start=len(values)
            for k in range((len(a)+len(b))//3):
                cell=k//2
                if k%2==0:ps=[(r,3*cell),(r,3*cell+1),(r+1,3*cell)]
                else:ps=[(r+1,3*cell+2),(r+1,3*cell+1),(r,3*cell+2)]
                ds=[int(rs[y][x]) for y,x in ps];values.append(25*ds[0]+5*ds[1]+ds[2]);xyz.append(ps)
            strips.append(dict(raw_rows=[r,r+1],glyph_lengths=[len(a),len(b)],interval=[start,len(values)],triangles=len(values)-start))
        assert values==corpus[n] and strips==d['strips'][n];coordinates[n]=xyz
        defs={'horizontal':[(line[i],line[i+1]) for line in rs for i in range(len(line)-1)]}
        for offset in (-1,0,1):defs['paired_row_offset'+str(offset)]=[(rs[r][c],rs[r+1][c+offset]) for r in range(0,len(rs),2) for c in range(len(rs[r])) if 0<=c+offset<len(rs[r+1])]
        neighbor[n]={k:dict(pairs=len(v),equal=sum(a==b for a,b in v)) for k,v in defs.items()}
    assert neighbor==d['raw_neighbors']
    for p in d['prefix_comparisons']:
        a,b=p['left'],p['right'];end=p['first_difference']
        assert corpus[a][1:end]==corpus[b][1:end] and corpus[a][end]!=corpus[b][end]
        assert [list(c) for c in coordinates[a][end]]==p['left_coordinates']
        assert [list(c) for c in coordinates[b][end]]==p['right_coordinates']
        diff=[[r,c] for r in range(2) for c in range(min(len(rows[a][r]),len(rows[b][r]))) if rows[a][r][c]!=rows[b][r][c]]
        assert diff==p['first_strip_differing_glyphs']
    assert len(d['prefix_comparisons'])==36 and not any(p['at_strip_boundary'] for p in d['prefix_comparisons'])
    assert d['full_within_panel_transitions']==1027 and d['body_only_transitions']==1018
    control=json.loads((HERE/'control_audit.json').read_bytes())
    for name,h in control['hashes'].items():assert sha(ROOT/name)==h
    fixtures=json.loads((ROOT/'experiments/isomorph_redundancy/controls.json').read_bytes())
    def metrics(data):
        out=[]
        for a,s,b,t,n in control['windows']:
            x=data[a][s:s+n];y=data[b][t:t+n]
            px=[x.index(v) for v in x];py=[y.index(v) for v in y];ok=px==py
            out.append(dict(isomorphic=ok,literal=x==y,length=n,distinct=len(set(x)),R=n-len(set(x)),
                            fixed=sum(v==w for v,w in dict(zip(x,y)).items()) if ok else None))
        return out
    assert metrics(corpus)==control['actual']
    assert [dict(seed=f['seed'],metrics=metrics(f['full'])) for f in fixtures]==control['controls']
    assert control['counts']==[0,0,0,0]
    out=dict(status='PASS',all_canonical_cells=1036,raw_glyph_cells=3108,prefix_comparisons=36,
             first_strip_lengths={n:[len(s) for s in rs[:2]] for n,rs in rows.items()},
             result_sha256=sha(HERE/'result.json'),auditor_sha256=sha(Path(__file__)),svg_sha256=sha(HERE/'first_strips.svg'))
    out['archived_fixed_window_control_audit']='PASS; all16controls/fourwindows'
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
