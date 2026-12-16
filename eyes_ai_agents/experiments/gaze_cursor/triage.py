import collections,hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
MOVES={1:(0,-1),2:(1,0),3:(0,1),4:(-1,0)}
def cursor(commands,reset,origin=(0,0)):
    x,y=origin;selected=[]
    for digit,position in commands:
        if digit==0:
            selected.append(dict(x=x,y=y,source=position))
            if reset:x,y=origin
        else:
            dx,dy=MOVES[digit];x+=dx;y+=dy
    return selected
test=[(2,None),(0,None),(1,None),(0,None),(0,None)]
assert [(p['x'],p['y'])for p in cursor(test,False)]==[(1,0),(1,-1),(1,-1)]
full=json.loads((R/'data/corpus.json').read_text())['full'];assert sum(map(len,full.values()))==1036
commands={}
for n,a in full.items():
    commands[n]=[]
    for i,v in enumerate(a):
        if i==0:continue
        commands[n].extend((d,[i,k])for k,d in enumerate([v//25,(v//5)%5,v%5]))
assert sum(map(len,commands.values()))==3081
def runstats(seq):
    counts=collections.Counter(seq);best=1;length=0;previous=None
    for x in seq:
        length=length+1 if x==previous else 1;best=max(best,length);previous=x
    return dict(count=len(seq),classes=len(counts),largest_class_count=max(counts.values()),longest_run=best)
results={}
for reset in [False,True]:
    panels={};coordinates=set();wrapped=set()
    for n,stream in commands.items():
        selections=cursor(stream,reset);shifted=cursor(stream,reset,(7,-11))
        assert [(q['x']-7,q['y']+11)for q in shifted]==[(q['x'],q['y'])for q in selections]
        a=[(q['x'],q['y'])for q in selections];b=[5*(q['y']%5)+q['x']%5 for q in selections]
        coordinates.update(a);wrapped.update(b)
        panels[n]=dict(selections=selections,mod5=b,unbounded_summary=runstats(a),mod5_summary=runstats(b))
    results['reset'if reset else'continuous']=dict(panels=panels,total_selections=sum(len(x['selections'])for x in panels.values()),
        joint_unbounded_classes=len(coordinates),joint_mod5_classes=len(wrapped))
out=dict(corpus_sha256=sha(R/'data/corpus.json'),code_sha256=sha(Path(__file__)),plan_sha256=sha(P/'PLAN.md'),
    coordinates='Source [trigram index, base5 digit index0..2], zero-based header-inclusive; decoded selections separate',
    first_trigrams_explicitly_omitted=9,processed_body_glyphs=3081,results=results,keys='none',preexposed=True)
(P/'result.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({mode:dict(total=x['total_selections'],unbounded_classes=x['joint_unbounded_classes'],mod5_classes=x['joint_mod5_classes'],
    panels={n:dict(unbounded=p['unbounded_summary'],mod5=p['mod5_summary'])for n,p in x['panels'].items()})for mode,x in results.items()},indent=2))
