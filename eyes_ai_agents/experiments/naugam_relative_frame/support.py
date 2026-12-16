import hashlib,json,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    assert not(HERE/'support.json').exists();begin=time.perf_counter();outcomes=[]
    for name in ['trace0.json','trace1.json','trace2.json','boundary.json']:
        trace=json.loads((HERE/name).read_bytes());n,d,s,k=trace['parameter'];counts=dict(body_cells=0,new_head_ties_after_hit=0,exact_posthit_equal=0,conservative_misses=0,initial_pair_false_ties=0,first5_new_ties=0,max_envelope=0);final=[]
        for panel in trace['panels']:
            initial={panel['initial']['H'],panel['initial']['P']};envelope=set(initial);hit=False
            for r in panel['records']:
                c=r['c'];support={i for i,v in enumerate(r['frame_before'])if i!=v};assert support<=envelope
                protected=c not in envelope;same=r['actual_head']==r['reference_head']
                if protected:assert same and r['reference_head']<k
                if hit and protected:
                    counts['new_head_ties_after_hit']+=1
                    if r['raw']<=5:counts['first5_new_ties']+=1
                if hit and same:
                    counts['exact_posthit_equal']+=1
                    if not protected:counts['conservative_misses']+=1
                counts['initial_pair_false_ties']+=c not in initial and not same
                if not protected:envelope.update([r['qx'],r['qc']])
                assert {i for i,v in enumerate(r['frame_after'])if i!=v}<=envelope
                if not same:hit=True
                counts['body_cells']+=1;counts['max_envelope']=max(counts['max_envelope'],len(envelope))
            final.append(dict(envelope=sorted(envelope),last_protected=panel['records'][-1]['c']not in envelope))
        outcomes.append(dict(trace=name,counts=counts,final=final,trace_sha256=sha(HERE/name)))
        if time.perf_counter()-begin>60:raise TimeoutError('Support replay budget')
    output=dict(status='PASS',outcomes=outcomes,script_sha256=sha(HERE/'support.py'),plan_sha256=sha(HERE/'SUPPORT_PLAN.md'),seconds=time.perf_counter()-begin,after_initial_formula_evaluation=True,no_actual_fit=True)
    (HERE/'support.json').write_text(json.dumps(output,indent=2)+'\n');print(json.dumps([{o['trace']:o['counts']}for o in outcomes],indent=2))
if __name__=='__main__':main()
