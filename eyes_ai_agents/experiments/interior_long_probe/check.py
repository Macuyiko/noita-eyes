"""N80 standalone source/input/proto/work/gate audit; no native calls."""
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PRIOR=HERE.parent/'interior_recency'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def positions(deck,k,row):
    q={c:i for i,c in enumerate(deck)};slots=[]
    for c in row:
        at=q[c]
        if at==k:return None
        slots.append(at)
        for card,p in list(q.items()):
            if card==c:q[card]=k
            elif at<k and at<p<=k:q[card]=p-1
            elif at>k and k<=p<at:q[card]=p+1
    return slots


def main():
    out=HERE/'results';r=json.loads((out/'result.json').read_text())
    bindings=json.loads((out/'bindings.json').read_text())
    for p,h in bindings['prior'].items():assert sha(ROOT/p)==h
    for p,h in bindings['current'].items():assert sha(HERE/p)==h
    for p,h in r['hashes'].items():assert sha(out/p)==h
    old=json.loads((PRIOR/'results/plant_0/input.json').read_text())
    data=json.loads((out/'input.json').read_text())
    assert data==dict(old,wall=600,deterministic=300)
    assert sum(map(len,data['rows']))==688
    assert r['parent_deadline']==720 and r['reaped'] and r['actual_target_fits']==0
    assert r['original_N79_admission_changed'] is False
    assert json.loads((PRIOR/'results/index.json').read_text())['admitted'] is False
    fit=r['fit'];gate=False;metrics=None
    if fit:
        assert r['exitcode']==0 and not r['kill_requested']
        assert fit==json.loads((out/'stdout.txt').read_text())
        original=json.loads((PRIOR/'results/plant_0/result.json').read_text())['fit']
        assert fit['model_proto_text_sha256']==original['model_proto_text_sha256']
        assert fit['model_proto_text_bytes']==original['model_proto_text_bytes']
        assert fit['model_counts']==original['model_counts']
        assert {Path(p).name:h for p,h in fit['dependencies'].items()}=={Path(p).name:h for p,h in original['dependencies'].items()}
        assert fit['workers']==1 and fit['seed']==old['seed']
        assert fit['wall_limit']==600 and fit['deterministic_limit']==300
        assert fit['input_sha256']==sha(out/'input.json')
        stages=[json.loads(line)['stage'] for line in (out/'events.jsonl').read_text().splitlines()]
        assert stages==['WORKER_ENTER','BUILD_ENTER','BUILD_EXIT','SOLVE_ENTER','SOLVE_EXIT','SERIALIZE']
        if fit['key']:
            c=json.loads((PRIOR/'results/plant_0/truth.json').read_text())
            truth=c['key'];key=fit['key'];mirrored=truth['depth']>41
            expected_deck=truth['deck'][::-1] if mirrored else truth['deck']
            expected_k=82-truth['depth'] if mirrored else truth['depth']
            exact=key['deck']==expected_deck and key['depth']==expected_k
            support=set(key['active']);prefix=True;slotcorrect=0;suffix=0
            assert sorted(key['deck'])==list(range(83)) and len(support)<=26 and key['depth'] not in support
            for row,known,returned in zip(c['rows'],c['slots'],key['prefix_slots']):
                got=positions(key['deck'],key['depth'],row)
                assert got is not None
                cut=2*len(row)//3
                prefix &= got[:cut]==returned and set(got[:cut])<=support
                truth_slots=[82-i if mirrored else i for i in known]
                slotcorrect+=sum(a==b for a,b in zip(got[:cut],truth_slots[:cut]))
                suffix+=sum(i in support for i in got[cut:])
            metrics={'exact_key_mod_reflection':exact,'prefix_replay':prefix,'prefix_slot_correct':slotcorrect,
                     'prefix_total':688,'suffix_membership':suffix,'suffix_total':348}
            gate=bool(exact and prefix and slotcorrect==688 and suffix>=0.9*348)
    else:assert r['kill_requested'] or r['exitcode']!=0
    report={'status':'PASS','runtime_probe_gate':gate,'metrics':metrics,
            'probe_status':fit['status'] if fit else 'UNKNOWN_OR_ERROR','same_model_input_seed_verified':True,
            'original_N79_admission_changed':False,'result_sha256':sha(out/'result.json'),
            'checker_sha256':sha(__file__),'actual_target_fits':0,'solution_claim':False,
            'limitations':'Previously exposed single planted instance, same-agent audit; no native-branch replay/global proof.'}
    with (out/'audit.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
    print(json.dumps(report,sort_keys=True))


if __name__=='__main__':main()
