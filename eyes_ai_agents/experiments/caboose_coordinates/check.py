import hashlib,json
from pathlib import Path
H=Path(__file__).resolve().parent;R=H.parent.parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    result=json.loads((H/'result.json').read_bytes())
    for p,h in result['hashes'].items():assert sha(R/p)==h
    source=(H/'isomorph_source.txt').read_text();caboose=(H/'caboose_source.txt').read_text()
    assert 'The-Caboose' in caboose and 'space of two characters' in caboose and 'West 1 and East 2' in caboose
    assert 'Isomorphs-(Gap-Patterns)' in source and 'Jan 16, 2026' in source
    for anchor in ['First at trigram 41, distance 28','First at trigram 41 (same position and CT as East 1), distance 30','First at trigram 46, distance 35']:
        assert anchor in source
    corpus=json.loads((R/'data/corpus.json').read_bytes());assert sum(len(corpus['full'][n]) for n in corpus['names'])==1036
    allhits=[];counts=[]
    expected=['OLPJ3P-O3','g+jX$j3g$','dN1D-15d-','&-`=Q`_&Q','IhY47YaI7']
    for literal,record in zip(expected,result['occurrences']):
        assert literal in source and literal==record['literal'] and len(literal)==9
        numeric=[ord(c)-32 for c in literal];matches=[]
        for n in corpus['names']:
            row=corpus['full'][n];at=0
            while at<=len(row)-len(numeric):
                if all(a==b for a,b in zip(row[at:at+9],numeric)):matches.append(dict(panel=n,start=at,end=at+9))
                at+=1
        assert matches==record['matches'];allhits.extend(matches);counts.append(len(matches))
        roles='A.B.CB.AC'
        for i in range(9):
            for j in range(i):assert (numeric[i]==numeric[j])==(roles[i]!='.' and roles[i]==roles[j])
    assert counts==[2,1,1,1,1] and len(allhits)==result['total_occurrences']==6
    starts={n:sorted(m['start'] for m in allhits if m['panel']==n) for n in corpus['names']}
    claims={'E1':(41,28),'W1':(41,30),'E2':(46,35)}
    shifts=[shift for shift in [0,-1] if all(starts[n]==[first+shift,first+shift+distance] for n,(first,distance) in claims.items())]
    assert starts==result['panel_starts'] and result['source_offset_shifts_matching']==shifts and len(shifts)==1
    assert all(not starts[n] for n in corpus['names'] if n not in ['E1','W1','E2'])
    out=dict(status='PASS',full_corpus_cells=1036,literals_checked=5,occurrences=6,positions='zero-based/header-inclusive/half-open',caboose='STILL_UNLOCATED',result_sha256=sha(H/'result.json'),checker_sha256=sha(H/'check.py'))
    (H/'check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))

if __name__=='__main__':main()
