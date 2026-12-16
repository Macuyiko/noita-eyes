import hashlib,itertools,json
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()

def pattern(row):
    seen={};return [seen.setdefault(c,len(seen)) for c in row]

def comparison(a,b):
    conflict=None
    for i in range(len(a)):
        for j in range(i):
            if (a[i]==a[j])!=(b[i]==b[j]):conflict=[j,i];break
        if conflict is not None:break
    return dict(left=a,right=b,left_pattern=pattern(a),right_pattern=pattern(b),isomorphic=conflict is None,conflict_relative_pair=conflict)

def main():
    path=R/'data/corpus.json';corpus=json.loads(path.read_bytes());rows=corpus['full'];assert sum(map(len,rows.values()))==1036
    source=(P/'source.txt').read_text(encoding='utf-8')
    assert 'The Caboose' in source and 'Nov 9, 2025' in source and 'two characters' in source
    assert 'The Funny' in source and 'Dec 4, 2025' in source and '4 different, 4 the same, 4 different, and then 13 the same' in source
    a,b=rows['E1'],rows['W1'];n=min(len(a),len(b));assert n==99
    runs=[];at=0
    for equal,group in itertools.groupby(x==y for x,y in zip(a,b)):
        size=sum(1 for _ in group);runs.append(dict(equal=equal,start=at,end=at+size,length=size));at+=size
    expected=[(False,4),(True,4),(False,4),(True,13)];matches=[]
    for i in range(len(runs)-3):
        selected=runs[i:i+4]
        if [(r['equal'],r['length']) for r in selected]==expected:
            blocks=[]
            for r in selected:
                start,end=r['start'],r['end'];record=dict(raw_interval=[start,end],equal=r['equal'],comparison=comparison(a[start:end],b[start:end]))
                if not r['equal'] and start>0:record['entry_inclusive']=dict(raw_interval=[start-1,end],comparison=comparison(a[start-1:end],b[start-1:end]))
                blocks.append(record)
            matches.append(dict(raw_interval=[selected[0]['start'],selected[-1]['end']],blocks=blocks))
    result=dict(corpus_sha256=sha(path.read_bytes()),source_sha256=sha((P/'source.txt').read_bytes()),source_kind='rendered_web_tool_text_not_raw_HTTP',source_pages=[
      dict(name='Caboose',url='https://github.com/Lymm37/eye-messages/wiki/The-Caboose',date='Nov 9, 2025',coordinate_reproduction='UNSPECIFIED_NO_EXACT_SNIPPET_OR_COORDINATES'),
      dict(name='Obstacle',url='https://github.com/Lymm37/eye-messages/wiki/The-Funny%E2%80%90looking-Obstacle',date='Dec 4, 2025',coordinate_reproduction='EXACT_EQUALITY_RUN_PROFILE')],
      raw_comparisons=n,runs=runs,profile_matches=matches,code_sha256=sha(Path(__file__).read_bytes()),plan_sha256=sha((P/'PLAN.md').read_bytes()),reproduction_plan_sha256=sha((P/'REPRODUCTION_PLAN.md').read_bytes()))
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(dict(runs=runs,profile_matches=matches),indent=2))

if __name__=='__main__':main()
