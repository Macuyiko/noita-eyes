import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()

def compare(record,a,b):
    assert record['left']==a and record['right']==b
    for row,patt in ((a,record['left_pattern']),(b,record['right_pattern'])):
        first=sorted({row.index(v) for v in row})
        assert patt==[first.index(row.index(v)) for v in row]
    bad=[(i,j) for j in range(len(a)) for i in range(j) if (a[i]==a[j])!=(b[i]==b[j])]
    assert record['isomorphic']==(not bad)
    if bad:assert tuple(record['conflict_relative_pair']) in bad
    else:assert record['conflict_relative_pair'] is None

def main():
    result=json.loads((P/'result.json').read_bytes());path=R/'data/corpus.json';corpus=json.loads(path.read_bytes());rows=corpus['full']
    assert sha(path.read_bytes())==result['corpus_sha256'] and sum(map(len,rows.values()))==1036
    assert result['code_sha256']==sha((P/'run.py').read_bytes()) and result['plan_sha256']==sha((P/'PLAN.md').read_bytes()) and result['reproduction_plan_sha256']==sha((P/'REPRODUCTION_PLAN.md').read_bytes())
    source=(P/'source.txt').read_bytes();assert result['source_sha256']==sha(source) and result['source_kind']=='rendered_web_tool_text_not_raw_HTTP'
    text=source.decode();assert 'The Caboose' in text and 'Nov 9, 2025' in text and 'Dec 4, 2025' in text
    assert '4 different, 4 the same, 4 different, and then 13 the same' in text
    a,b=rows['E1'],rows['W1'];values=[a[i]==b[i] for i in range(min(len(a),len(b)))];assert len(values)==result['raw_comparisons']==99
    boundaries=[0]+[i for i in range(1,len(values)) if values[i]!=values[i-1]]+[len(values)]
    runs=[dict(equal=values[start],start=start,end=end,length=end-start) for start,end in zip(boundaries,boundaries[1:])]
    assert runs==result['runs']
    starts=[i for i in range(len(runs)-3) if [(r['equal'],r['length']) for r in runs[i:i+4]]==[(False,4),(True,4),(False,4),(True,13)]]
    assert len(starts)==len(result['profile_matches'])==1
    for i,match in zip(starts,result['profile_matches']):
        selected=runs[i:i+4];assert match['raw_interval']==[selected[0]['start'],selected[-1]['end']]
        assert len(match['blocks'])==4
        for run,block in zip(selected,match['blocks']):
            start,end=run['start'],run['end'];assert block['raw_interval']==[start,end] and block['equal']==run['equal']
            compare(block['comparison'],a[start:end],b[start:end])
            if not run['equal'] and start>0:
                extra=block['entry_inclusive'];assert extra['raw_interval']==[start-1,end];compare(extra['comparison'],a[start-1:end],b[start-1:end])
    assert result['source_pages'][0]['coordinate_reproduction']=='UNSPECIFIED_NO_EXACT_SNIPPET_OR_COORDINATES'
    # Previously recorded N335 source certificate, not a new location search.
    assert (a[7],a[25],b[7],b[25])==(29,80,29,29)
    old=R/'experiments/stutter_change_bound/RESULTS.md'
    receipt=dict(status='PASS',profile_raw_interval=result['profile_matches'][0]['raw_interval'],raw_comparisons=99,
      local_different_blocks_isomorphic=[x['comparison']['isomorphic'] for x in result['profile_matches'][0]['blocks'] if not x['equal']],
      existing_N335_context=dict(compared_raw=[7,25],ordinary_entry_top_required_difference_interval=[8,26],old_report_sha256=sha(old.read_bytes())),
      result_sha256=sha((P/'result.json').read_bytes()),checker_sha256=sha(Path(__file__).read_bytes()))
    (P/'check.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');print(json.dumps(receipt,indent=2))

if __name__=='__main__':main()
