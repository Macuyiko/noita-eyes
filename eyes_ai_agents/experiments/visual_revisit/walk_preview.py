"""One exploratory literal compass reading; no fitting or parameter sweep."""
import hashlib,json,random,sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT))
from eyes import parse_transcription

sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
D=((0,0),(0,1),(1,0),(0,-1),(-1,0))

def walk(digits):
    x=y=0;points=[(x,y)]
    for d in digits:
        a,b=D[d];x+=a;y+=b;points.append((x,y))
    return points

def main():
    doc=json.loads((ROOT/'data/corpus.json').read_text());corpus=doc['full']
    assert sha(ROOT/'data/corpus.json')=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    # Transcription supplies only already-verified spatial coordinates. Every
    # analyzed direction below is reconstructed from the SOLE corpus.json.
    parsed,coordinates=parse_transcription();assert parsed==corpus
    assert walk([2,2,1,1,4,4,3,3])[-1]==(0,0)
    cases=[]
    for i,name in enumerate(doc['names']):
        grid={}
        for v,coords in zip(corpus[name],coordinates[name]):
            for d,rc in zip((v//25,v//5%5,v%5),coords):
                assert rc not in grid;grid[rc]=d
        rows=[[grid[rc] for rc in sorted(grid) if rc[0]==r] for r in sorted({r for r,c in grid})]
        digits=[d for row in rows for d in row];assert len(digits)==3*len(corpus[name])
        order=list(range(len(rows)));random.Random(20261105+i).shuffle(order)
        control=[d for j in order for d in rows[j]]
        a,b=walk(digits),walk(control);assert a[-1]==b[-1]
        assert a[-1]==(digits.count(2)-digits.count(4),digits.count(1)-digits.count(3))
        cases.append(dict(name=name,glyphs=len(digits),counts=[digits.count(d) for d in range(5)],
                          endpoint=list(a[-1]),row_shuffle=order,points=a,control_points=b))
    assert sum(c['glyphs'] for c in cases)==3108
    # Uniform aspect and a shared automatic viewport; no detrending, rotation,
    # scaling of individual paths, stroke segmentation or shape selection.
    allpts=[p for c in cases for field in ['points','control_points'] for p in c[field]]
    xmin=min(x for x,y in allpts)-3;xmax=max(x for x,y in allpts)+3
    ymin=min(y for x,y in allpts)-3;ymax=max(y for x,y in allpts)+3
    fig,axes=plt.subplots(3,3,figsize=(12,9),layout='constrained')
    for ax,c in zip(axes.flat,cases):
        a=c['points'];b=c['control_points'];ax.plot([x for x,y in b],[y for x,y in b],color='#c6c9cf',lw=1,label='row order shuffled')
        ax.plot([x for x,y in a],[y for x,y in a],color='#2159a6',lw=1.1,label='visible row order')
        ax.scatter([0],[0],c='#0a8d62',s=24,zorder=4);ax.scatter([a[-1][0]],[a[-1][1]],c='#d33c3c',s=24,zorder=4)
        ax.set_title(f"{c['name']}  end {tuple(c['endpoint'])}");ax.set_aspect('equal');ax.set_xlim(xmin,xmax);ax.set_ylim(ymin,ymax)
        ax.grid(alpha=.15);ax.tick_params(labelsize=8)
    fig.suptitle('Literal compass steps: one eye = one step; forward-facing = stay\nBlue: visible row order   Gray: one row shuffle\nGreen: start   Red: end   Equal scale for every panel',fontsize=13)
    fig.savefig(P/'literal_compass_preview.png',dpi=150);plt.close(fig)
    result=dict(scope='Exploratory one-rule visual triage; no cipher, language or general drawing exclusion.',
                corpus_sha256=sha(ROOT/'data/corpus.json'),coordinate_source_sha256=sha(ROOT/'data/raw/messages.txt'),
                code_sha256=sha(Path(__file__)),matplotlib_version=matplotlib.__version__,
                model='0 stay,1 up,2 right,3 down,4 left; unit steps; raster glyph order reconstructed from canonical corpus and verified coordinates',
                control='One fixed-seed row permutation per panel; preserves each complete row and all direction counts, not all cross-row contexts. No significance claim.',
                fitting=0,variants=1,all_data_previously_exposed=True,full_symbols=1036,glyphs=3108,
                cases=[{k:v for k,v in c.items() if k not in ['points','control_points']} for c in cases],
                figure_sha256=sha(P/'literal_compass_preview.png'))
    (P/'literal_compass_preview.json').write_text(json.dumps(result,indent=2)+'\n')
    print([(c['name'],c['endpoint']) for c in cases])
if __name__=='__main__':main()
