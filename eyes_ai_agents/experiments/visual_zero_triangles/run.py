import hashlib,json,sys
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent;sys.path.insert(0,str(R))
import eyes
sha=lambda b:hashlib.sha256(b).hexdigest()

def triangles(glyphs):
    # A horizontal nearest-neighbor pair supplies the triangle's unique base.
    embedded={(2*c+(r%2),r):(r,c) for r,c in glyphs};out=set()
    for (x,y),a in embedded.items():
        b=embedded.get((x+2,y))
        if b is None:continue
        for dy in [-1,1]:
            c=embedded.get((x+1,y+dy))
            if c is not None:out.add(tuple(sorted([a,b,c])))
    return sorted(out)

def main():
    two={(r,c):0 for r in range(2) for c in range(3)};three={(r,c):0 for r in range(3) for c in range(3)}
    assert len(triangles(two))==4 and len(triangles(three))==8
    changed=dict(three);changed[1,1]=1
    assert sum(all(changed[p]==0 for p in t) for t in triangles(changed))==len([t for t in triangles(three) if (1,1) not in t])
    cp=R/'data/corpus.json';raw=cp.read_bytes();assert sha(raw)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    full=json.loads(raw)['full'];parsed,coords=eyes.parse_transcription();assert parsed==full and sum(map(len,full.values()))==1036
    records=[]
    for name,row in full.items():
        glyphs={};canonical=set();owners={}
        for i,(value,positions) in enumerate(zip(row,coords[name],strict=True)):
            digits=[value//25,(value//5)%5,value%5]
            for slot,(pos,digit) in enumerate(zip(positions,digits,strict=True)):
                assert pos not in glyphs;glyphs[pos]=digit;owners[pos]=[i,slot]
            canonical.add(tuple(sorted(positions)))
        assert len(glyphs)==3*len(row)
        all_triangles=triangles(glyphs);assert canonical<=set(all_triangles)
        zero=[t for t in all_triangles if all(glyphs[p]==0 for p in t)]
        canonical_zero=[i for i,v in enumerate(row) if v==0]
        assert len([t for t in zero if t in canonical])==len(canonical_zero)
        records.append(dict(panel=name,glyphs=[[r,c,d] for (r,c),d in sorted(glyphs.items())],elementary_triangles=len(all_triangles),canonical_zero_positions=canonical_zero,zero_triangles=[dict(glyph_coordinates=t,canonical=t in canonical,owners=[owners[p] for p in t]) for t in zero]))
    dependencies={str(p.relative_to(R)):sha(p.read_bytes()) for p in [cp,R/'data/raw/messages.txt',R/'eyes.py',Path(__file__),P/'PLAN.md']}
    result=dict(dependencies=dependencies,geometry='x=2*column+row%2,y=row; horizontal edge2, diagonal delta(1,1)',records=records,calibration=dict(two_row_triangles=triangles(two),three_row_triangles=triangles(three),changed_zero_triangles=[t for t in triangles(changed) if all(changed[p]==0 for p in t)]))
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps([dict(panel=x['panel'],all_triangles=x['elementary_triangles'],canonical_zeros=len(x['canonical_zero_positions']),all_zero_triangles=len(x['zero_triangles'])) for x in records]))
if __name__=='__main__':main()
