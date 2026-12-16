"""Offline N78 receipt and literal-context audit. No fetch, execute, or fit."""
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def validate(rows):
    assert [a['id'] for a in rows]==['A01','A02','A03','A04','A05','A06']
    assert len(rows)==6
    for a in rows:
        assert a['status']==200
        p=ROOT/a['body']
        assert p.resolve().is_relative_to((HERE/'sources').resolve())
        assert p.stat().st_size==a['bytes'] and sha(p)==a['sha256']
        assert a['requested_url'].startswith('https://')


def main():
    receipts=[HERE/f'receipt_{i}.json' for i in range(1,4)]
    rows=[]
    for p in receipts:
        r=json.loads(p.read_text())
        for name,h in r['hashes'].items():assert sha(HERE/name)==h
        rows+=r['acquisitions']
    validate(rows)
    discovery=json.loads((HERE/'discovery.json').read_text())
    assert len(discovery['queries'])==discovery['query_calls']==4
    assert discovery['batched_web_calls']==1
    assert discovery['target_metric_recovered_from_search_snippets'] is False
    bodies={r['id']:(ROOT/r['body']).read_text(encoding='utf-8') for r in rows}
    # Short anchors locate full saved context; no imported remote directives.
    anchors={'A01':['TODO','text_alignment.ipynb'],
             'A02':['It did not solve the puzzle.','FINDINGS.md'],
             'A03':['pt-chain + p4 + collision fix','Where it fails: the gap-4 magnitude.'],
             'A04':['def find_alignments(str_list):','min_len = min([len(text) for text in str_list])'],
             'A05':['a spurious key satisfies it','three 100-symbol messages do not solve in','section 2.5'],
             'A06':['def build(msgs,k,smax,hint=None):','msgs=[v[1:] for v in eyes.values()]','solve(msgs,k,A+1']}
    spans=[]
    for sid,needles in anchors.items():
        for needle in needles:
            assert needle in bodies[sid],(sid,needle)
            at=bodies[sid].index(needle)
            spans.append({'id':sid,'needle':needle,'start':at,'end':at+len(needle)})
    # Damaged real metadata/context and promoted-scope negatives.
    bad=json.loads(json.dumps(rows));bad[0]['sha256']='0'*64
    try:validate(bad)
    except AssertionError:pass
    else:raise AssertionError('wrong body hash accepted')
    bad=json.loads(json.dumps(rows));bad[1]['id']='A01'
    try:validate(bad)
    except AssertionError:pass
    else:raise AssertionError('duplicate source accepted')
    assert 'the exact75percentmetric was authenticated' not in bodies['A06']
    report={'status':'PASS','explicit_acquisitions':6,'HTTP200':6,'total_body_bytes':sum(r['bytes'] for r in rows),
            'query_count':4,'query_batches':1,'context_anchors':spans,'artifact_negatives':2,
            'original_metric_recovered':False,'source_execution':False,'target_fits':0,'solution_claim':False,
            'receipt_hashes':{p.name:sha(p) for p in receipts},'checker_sha256':sha(__file__),
            'provenance_units':[['A01','A04'],['A02','A05','A06'],['A03']],
            'limits':'Saved HTTPS source context only, not author/game authentication or independent empirical replication.'}
    with (HERE/'audit.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
    print('PASS',report['total_body_bytes'],'bytes;6saved sources;16context anchors;metric NOT recovered.')


if __name__=='__main__':main()
