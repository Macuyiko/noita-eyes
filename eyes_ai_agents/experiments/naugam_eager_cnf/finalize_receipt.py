"""Finish a terminal run after correcting a receipt-only helper path typo."""
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]

def main():
    control=json.loads((HERE/'control.json').read_bytes())
    assert (HERE/'control_checkpoint.json').exists()
    checkpoint=json.loads((HERE/'control_checkpoint.json').read_bytes()); assert checkpoint['stage']=='TERMINAL'
    executed=HERE/'run_executed.py'; current=HERE/'run.py'
    if not executed.exists(): executed.write_bytes(current.read_bytes())
    old=executed.read_bytes(); assert b'ENCODER,R.HELPER,' in old
    corrected=old.replace(b'ENCODER,R.HELPER,',b'ENCODER,B.HELPER,')
    current.write_bytes(corrected)
    note=dict(status='POSTPROCESS_CORRECTION',reason='Receipt builder referenced R.HELPER instead of B.HELPER after all fitting/gating completed.',
        native_search_rerun=False,model_changed=False,executed_producer_sha256=hashlib.sha256(old).hexdigest(),corrected_producer_sha256=hashlib.sha256(corrected).hexdigest())
    (HERE/'postprocess.json').write_text(json.dumps(note,indent=2)+'\n')
    src=json.loads((HERE/'source.json').read_bytes()); coverage=src['coverage']
    admitted=coverage['full_eyes']==83 and coverage['train_eyes']>=82 and coverage['train_heads']==41
    gate=control['gate_pass']; assert (HERE/'target.json').exists()==gate
    paths=[ROOT/'data/corpus.json',ROOT/'experiments/naugam_incremental_cnf/run.py',ROOT/'experiments/naugam_lazy_swaps/run.py',
        ROOT/'experiments/naugam_transport_hall/run.py',ROOT/'experiments/naugam_transport_hall/audit.py',ROOT/'experiments/naugam_word_transport/audit.py',ROOT/'experiments/naugam_trie_recovery/audit.py',
        ROOT/'experiments/naugam_incremental_cnf/preflight.json',ROOT/'experiments/naugam_incremental_cnf/audit.py',ROOT/'experiments/naugam_incremental_cnf/audit.json',
        HERE/'PLAN.md',current,executed,Path(__file__),HERE/'postprocess.json',HERE/'preflight.json',HERE/'source.json',HERE/'control.json',HERE/'audit.py']
    paths+=sorted(HERE.glob('*.cnf'))+sorted(HERE.glob('*_schema.json'))+sorted(HERE.glob('*_checkpoint.json'))
    if gate: paths.append(HERE/'target.json')
    result=dict(coverage_admitted=admitted,gate_pass=gate,target_admitted=gate,hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n'); print('Receipt finalized; native result unchanged.')

if __name__=='__main__': main()
