"""Verify the archived inputs and both solver outputs before combining the case split."""
import json
import re
import sys
from pathlib import Path
from run import HERE, EXP, TRACK, load, sha

def main():
    base=EXP/'naugam_second_head_proofs'
    earlier=load(TRACK/'audit.json')
    corpus=EXP.parent/'data/corpus.json'
    assert earlier['corpus_sha256']==sha(corpus)
    results=load(HERE/'result.json')
    jobs={(r['q'],r['solver']):r for r in results}
    assert len(results)==len(jobs)==2*len(earlier['open41'])
    checked=[]
    seconds={}
    for q in earlier['open41']:
        seconds[q]={}
        for kind in ['portfolio','proof']:
            r=jobs[q,kind]
            log=HERE/f'{kind}{q}.log'
            txt=log.read_text()
            assert sha(log)==r['log_sha256']
            assert r['cnf_sha256']==load(TRACK/f'q{q}.json')['cnf_sha256']
            assert txt.startswith(r['cnf_sha256'])
            if kind=='portfolio':
                assert r['rc']==20 and 's UNSATISFIABLE' in txt
                assert 'Producers: 4, Consumers: 4' in txt
                assert len(re.findall(r'\| K\d\s*\|\s*[1-9]\d*\s*\|',txt))==4
                seconds[q][kind]=float(re.search(r'Resolution time: ([\d.]+)',txt)[1])
            elif r['verified']:
                assert r['rc']==20 and txt.count('s VERIFIED')==2
                assert sha(HERE/f'q{q}.lrat')==r['proof_sha256']
                checked.append(q)
                seconds[q][kind]=float(re.search(r'total real time since initialization:\s+([\d.]+)',txt)[1])
            else:
                assert r['rc']==124 and 'solve_exit 124' in txt
    remaining=sorted(set(earlier['open41'])-set(checked))
    remaining40=[q for q in earlier['open40'] if {q,q+1}<=set(remaining)]
    report=dict(checked=checked,open41=remaining,open40=remaining40,solver_seconds=seconds,
        corpus_sha256=sha(corpus),prior_audit_sha256=sha(TRACK/'audit.json'),base_cover_sha256=sha(base/'final.json'),
        run_sha256=sha(HERE/'run.py'),checker_sha256=sha(Path(__file__)),results_sha256=sha(HERE/'result.json'))
    from masks import classify
    report["forty_head_shapes"]=classify()
    report["shape_checker_sha256"]=sha(HERE/"masks.py")
    (HERE/'audit.json').write_text(json.dumps(report,indent=2))
    summary=f'Four-worker Painless found UNSAT in all four outstanding cases. Checked LRAT for {checked}; remaining width41 cases {remaining}, width40 cases {remaining40}.'
    timing='\n'.join(f"| {q} | {s['portfolio']:.2f} | "+(f"{s['proof']:.2f}" if 'proof' in s else 'time limit')+' |' for q,s in seconds.items())
    (HERE/'RESULTS.md').write_text('# Final four ordinary-header branches at D=33 and right S=8\n\n'+summary+'\n\n| Common second head | Four-worker Kissat portfolio seconds | Single-core proof solver seconds |\n|---|---:|---:|\n'+timing+'\n\nThe proof times omit certificate checking. Each completed LRAT was independently checked twice against its exact CNF. The portfolio limit was 120 seconds and the proof solver limit was 600 seconds. N1014 validated the physical clauses on two known-key full-length plants and reconstructed all added clauses independently. N1015 tested the identical solver configuration on a known contradiction. The CNFs in this follow-up are unchanged from N1014.\n\nEvery panel starts with the same arbitrary deck, the first symbol is encrypted, and each of the 1036 previously exposed cells may use any input within the read window. Coordinates start at zero, include headers, and ranges are half-open. No held-out data or assumed plaintext equalities were used. Width 40 requires two adjacent possible width-41 second heads by the checked N1012 translation. The earlier N862 native negative covered this exact configuration; this follow-up tests independent proof coverage. The behavior of other offsets, independent decks, and unrestricted first inputs followed by a narrower read window is a separate question.\n')
    with (HERE/"RESULTS.md").open("a") as f:
        f.write("\nFor an arbitrary fixed read set that prevents all possible adjacent repeats, the allowed slots are independent on the 83-cycle of step 41. At size 41 the gaps are forty 2s and one 3, giving a contiguous physical window since twice 41 is -1 modulo 83. At size 40 the forty gaps have three spare units beyond their minimum of two. If two spare units land in the same gap, one more read slot can be inserted. If all land in distinct gaps the mask is maximal at size 40. Enumeration in masks.py checks extension both by inserting every slot and by testing all translated width-41 windows. Modulo deck rotations there are 40 extendible shapes and 247 maximal irregular shapes. The latter are outside the contiguous-window proof. These counts concern possible configurations before fitting any ciphertext.\n")
    sys.path.insert(0,str(EXP/'suffix_ring_tempering'))
    from register import register
    register('N1015',['N1016','Final four ordinary-header two-card branches at D33 right S8','OBSERVED',summary+' AuditSHA256='+sha(HERE/'audit.json'),'experiments/naugam_final_four/RESULTS.md','Use scoped certificate coverage together with N1010 and N1012; other offsets and reset conventions remain separate.'],HERE,'audit.json')
    print(summary)
if __name__=='__main__':main()
