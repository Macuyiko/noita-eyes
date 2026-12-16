import copy,hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;sha=lambda b:hashlib.sha256(b).hexdigest()
r=json.loads((P/'report.json').read_text());out=copy.deepcopy(r);changes=[]
for f in out['functions']:
    ins=f['instructions'];returns=[i for i,x in enumerate(ins) if x['mnemonic'].split()[-1] in ('ret','retf')];assert returns
    cut=returns[0]+1
    if cut<len(ins):changes.append({'va':f['va'],'original_instruction_count':len(ins),'corrected_instruction_count':cut,'first_return_mnemonic':ins[cut-1]['mnemonic']})
    f['instructions']=ins[:cut];last=f['instructions'][-1];f['decoded_bytes']=last['file_offset']+len(bytes.fromhex(last['bytes']))-f['file_offset'];f['ends_at_ret']=True;vs={x['va'] for x in f['instructions']};f['calls']=[x for x in f['calls'] if x['call_va'] in vs];f['branches']=[x for x in f['branches'] if x['from_va'] in vs]
    for x in f['branches']:x['target_in_listing']=x['target_va'] in vs
    f['all_direct_branch_targets_in_listing']=all(x['target_in_listing'] for x in f['branches'])
assert changes==[{'va':0xdfccca,'original_instruction_count':10,'corrected_instruction_count':3,'first_return_mnemonic':'repz ret'}]
out['status']='CORRECTED_FIRST_RETURN_BOUNDARY_WITH_PREFIXED_RET';out['correction']={'original_report_sha256':sha((P/'report.json').read_bytes()),'corrector_sha256':sha(Path(__file__).read_bytes()),'changes':changes,'scope':'Original report/listing preserved; 24 extra decoded bytes clipped in one helper. Source acquisition, targets, gates, root/shared selection unchanged.'}
(P/'report_corrected.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out['correction']))
