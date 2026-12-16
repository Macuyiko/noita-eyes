import hashlib,json
from pathlib import Path
H=Path(__file__).resolve().parent;R=H.parent.parent
STRINGS=['OLPJ3P-O3','g+jX$j3g$','dN1D-15d-','&-`=Q`_&Q','IhY47YaI7']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pattern(s):
    labels={};return [labels.setdefault(c,len(labels)) for c in s]
def main():
    corpus=json.loads((R/'data/corpus.json').read_bytes());names=corpus['names'];rows=corpus['full'];assert sum(len(rows[n]) for n in names)==1036
    occurrences=[]
    for literal in STRINGS:
        assert len(literal)==9;hits=[]
        for n in names:
            display=''.join(chr(v+32) for v in rows[n])
            for start in range(len(display)-8):
                if display[start:start+9]==literal:hits.append(dict(panel=n,start=start,end=start+9))
        occurrences.append(dict(literal=literal,pattern=pattern(literal),matches=hits))
    panel_starts={n:sorted(m['start'] for record in occurrences for m in record['matches'] if m['panel']==n) for n in names}
    expected=pattern('axbcybaze') # overwritten below with independently described equality roles
    expected=[0,1,2,3,4,2,5,0,4]
    assert all(record['pattern']==expected for record in occurrences)
    claims={'E1':(41,28),'W1':(41,30),'E2':(46,35)}
    conventions=[]
    for shift in [0,-1]:
        if all(panel_starts[n]==[first+shift,first+shift+distance] for n,(first,distance) in claims.items()):conventions.append(shift)
    assert conventions==[0]
    r=dict(coordinates='zero-based/header-inclusive/half-open; source offsets match without conversion',occurrences=occurrences,panel_starts=panel_starts,source_offset_shifts_matching=conventions,total_occurrences=sum(len(x['matches']) for x in occurrences),caboose_status='STILL_UNLOCATED: no exact two-cell insertion endpoints supplied by these two pages',source_urls=['https://github.com/Lymm37/eye-messages/wiki/The-Caboose','https://github.com/Lymm37/eye-messages/wiki/Isomorphs-(Gap-Patterns)'],hashes={str(p.relative_to(R)).replace('\\','/'):sha(p) for p in [H/'PLAN.md',H/'REPRODUCTION_PLAN.md',H/'run.py',H/'caboose_source.txt',H/'isomorph_source.txt',R/'data/corpus.json']})
    (H/'result.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(dict(starts=panel_starts,total=r['total_occurrences'],caboose=r['caboose_status'])))

if __name__=='__main__':main()
