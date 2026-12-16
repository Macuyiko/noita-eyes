import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];OLD=P.parent/'interview_audio';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not (P/'manifest.json').exists();index=json.loads((OLD/'index.json').read_text());review=json.loads((OLD/'REVIEW.json').read_text());audit=json.loads((OLD/'audit.json').read_text());assert index['transcription_sha256']==sha(OLD/'transcription.json') and review['reviewed_context_ids']==[c['id'] for c in index['contexts']]
for c in index['contexts']:assert sha(OLD/c['file'])==c['sha256']
segments=index['segments'];assert [s['id'] for s in segments]==list(range(1324));old={s for c in index['contexts'] for s in c['segment_ids']};remaining=sorted(set(range(len(segments)))-old);runs=[]
for i in remaining:
    if runs and i==runs[-1][-1]+1:runs[-1].append(i)
    else:runs.append([i])
selected=sorted(set(remaining)|{i for run in runs for i in (run[0]-1,run[-1]+1) if 0<=i<len(segments)});bundles=[];current=[];words=0
for i in selected:
    size=len(segments[i]['text'].split())
    if current and words+size>1800:bundles.append(current);current=[];words=0
    current.append(i);words+=size
if current:bundles.append(current)
records=[]
for j,ids in enumerate(bundles):
    name=f'bundle{j:02d}.txt';text='\n'.join(f"[{i} {segments[i]['start']:.2f}:{segments[i]['end']:.2f}] {segments[i]['text']}" for i in ids)+'\n';(P/name).write_text(text,encoding='utf8');records.append({'id':j,'file':name,'segment_ids':ids,'words':sum(len(segments[i]['text'].split()) for i in ids),'sha256':sha(P/name)})
out={'status':'PREPARED_N197_UNREAD_MACHINE_TEXT','old_reviewed_segment_ids':sorted(old),'remaining_segment_ids':remaining,'contiguous_runs':runs,'boundary_neighbor_ids':sorted(set(selected)-set(remaining)),'bundles':records,'total_segments':len(segments),'remaining_words':sum(len(segments[i]['text'].split()) for i in remaining),'bindings':{str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in (OLD/'audit.json',OLD/'index.json',OLD/'REVIEW.json',OLD/'transcription.json',P/'PROTOCOL.md',P/'prepare.py')}};(P/'manifest.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'previously_reviewed_segments':len(old),'remaining_segments':len(remaining),'boundary_neighbors':len(selected)-len(remaining),'remaining_words':out['remaining_words'],'bundles':[(r['id'],r['words'],len(r['segment_ids'])) for r in records]}))
