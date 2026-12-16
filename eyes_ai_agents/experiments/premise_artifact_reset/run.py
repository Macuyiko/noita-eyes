import csv
import itertools
import json
from hashlib import sha256
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
import eyes

def sha(p):return sha256(p.read_bytes()).hexdigest()
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n')

def main():
    corpus=eyes.load_corpus();parsed,coords=eyes.parse_transcription();assert corpus==parsed
    grids={};strips={}
    for name,word in corpus.items():
        grid={}
        for value,xyz in zip(word,coords[name],strict=True):
            for position,digit in zip(xyz,(value//25,value//5%5,value%5),strict=True):
                assert tuple(position) not in grid;grid[tuple(position)]=digit
        grids[name]=grid
        strips[name]=[]
        for row in sorted({r//2*2 for r,c in grid}):
            ids=[i for i,xyz in enumerate(coords[name]) if min(r for r,c in xyz)==row]
            lengths=[sum(r==rr for r,c in grid) for rr in (row,row+1)]
            strips[name].append(dict(raw_rows=[row,row+1],glyph_lengths=lengths,
                                     interval=[min(ids),max(ids)+1],triangles=len(ids)))
    pairs=[]
    for a,b in itertools.combinations(eyes.NAMES,2):
        end=1
        while end<min(len(corpus[a]),len(corpus[b])) and corpus[a][end]==corpus[b][end]:end+=1
        left=coords[a][end];right=coords[b][end]
        pairs.append(dict(left=a,right=b,literal_prefix=[1,end],first_difference=end,
                          left_value=corpus[a][end],right_value=corpus[b][end],
                          left_coordinates=left,right_coordinates=right,
                          left_digits=[grids[a][tuple(p)] for p in left],right_digits=[grids[b][tuple(p)] for p in right],
                          first_strip_end=strips[a][0]['interval'][1],
                          at_strip_boundary=end in {s['interval'][0] for s in strips[a][1:]},
                          cells_before_first_strip_end=strips[a][0]['interval'][1]-end,
                          first_strip_differing_glyphs=[list(p) for p in sorted(grids[a]) if p[0]<2 and p in grids[b] and grids[a][p]!=grids[b][p]]))
    neighbor={}
    for name,grid in grids.items():
        definitions={'horizontal':[((r,c),(r,c+1)) for r,c in grid if (r,c+1) in grid]}
        for offset in (-1,0,1):
            definitions['paired_row_offset'+str(offset)]=[((r,c),(r+1,c+offset)) for r,c in grid if r%2==0 and (r+1,c+offset) in grid]
        neighbor[name]={key:dict(pairs=len(ps),equal=sum(grid[a]==grid[b] for a,b in ps)) for key,ps in definitions.items()}
    summary={}
    for key in neighbor['E1']:
        summary[key]={field:sum(neighbor[n][key][field] for n in eyes.NAMES) for field in ('pairs','equal')}
    out=dict(symbols=sum(map(len,corpus.values())),glyphs=sum(map(len,grids.values())),
             full_within_panel_transitions=sum(len(w)-1 for w in corpus.values()),
             body_only_transitions=sum(len(w)-2 for w in corpus.values()),
             adjacent_equal_trigrams=sum(a==b for w in corpus.values() for a,b in zip(w,w[1:])),
             strips=strips,prefix_comparisons=pairs,raw_neighbors=neighbor,raw_neighbor_totals=summary,
             coordinates='canonicalzero-based/header-inclusive/half-open; raw glyph(row,column) zero-based',
             hashes={str(p.relative_to(ROOT)):sha(p) for p in [ROOT/'data/corpus.json',ROOT/'data/raw/messages.txt',ROOT/'eyes.py',HERE/'PLAN.md',Path(__file__)]})
    save('result.json',out)
    with (HERE/'prefix_boundaries.csv').open('w',newline='') as f:
        writer=csv.writer(f);writer.writerow(['left','right','first_difference','first_strip_end','at_strip_boundary','left_value','right_value'])
        for p in pairs:writer.writerow([p[k] for k in ('left','right','first_difference','first_strip_end','at_strip_boundary','left_value','right_value')])
    # Direct first-strip glyph projection; orange cells differ from the other panel.
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1020" height="400" viewBox="0 0 1020 400">',
         '<rect width="1020" height="400" fill="#fff"/>',
         '<text x="20" y="25" font-family="sans-serif" font-size="16">First glyph strip: orange = differing raw digit; brackets = first differing triangle</text>']
    for section,(a,b) in enumerate((('E1','W1'),('E4','W4'))):
        p=next(p for p in pairs if p['left']==a and p['right']==b)
        ybase=65+section*175
        for j,name in enumerate((a,b)):
            svg.append(f'<text x="20" y="{ybase+j*65+14}" font-family="sans-serif">{name}</text>')
            for (r,c),digit in sorted(grids[name].items()):
                if r>=2:continue
                x=85+c*23;y=ybase+j*65+r*23
                fill='#ffd090' if [r,c] in p['first_strip_differing_glyphs'] else '#edf2f5'
                svg.append(f'<rect x="{x}" y="{y}" width="21" height="21" fill="{fill}"/>')
                svg.append(f'<text x="{x+6}" y="{y+15}" font-family="monospace" font-size="14">{digit}</text>')
            for r,c in coords[name][p['first_difference']]:
                if r<2:svg.append(f'<rect x="{84+c*23}" y="{ybase+j*65+r*23-1}" width="23" height="23" fill="none" stroke="#9a2020" stroke-width="2"/>')
        svg.append(f'<text x="85" y="{ybase+126}" font-family="sans-serif" font-size="13">First differing triangle {p["first_difference"]}; first strip ends at {p["first_strip_end"]} (half-open).</text>')
    svg.append('</svg>');(HERE/'first_strips.svg').write_text('\n'.join(svg)+'\n')
    print(json.dumps(dict(transitions=[out['full_within_panel_transitions'],out['body_only_transitions']],
                         prefix_breaks=sorted({p['first_difference'] for p in pairs}),
                         at_strip_boundary=sum(p['at_strip_boundary'] for p in pairs),neighbors=summary,
                         first_strips={n:strips[n][0] for n in eyes.NAMES})))

if __name__=='__main__':main()
