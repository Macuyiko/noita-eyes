import csv,hashlib,io,json,re
from pathlib import Path
H=Path(__file__).resolve().parent;R=H.parent.parent;OLD=Path('C:/Users/Seppe/Desktop/eyes')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
newpaths=['experiments/single_hold_bridge/RESULTS.md','experiments/array_hold_recovery/RESULTS.md','experiments/hold_array_all_sizes/RESULTS.md','experiments/hold_array_card_traces/RESULTS.md','experiments/bank_tokens/RESULTS.md','experiments/token_dictionary/RESULTS.md','experiments/common_pair_codec/RESULTS.md','data/corpus.json']
oldpaths=['gak_shape_sweep.py','two_lane_phase_gap_analysis.py','compression_pipeline_analysis.py','compressor_ceiling_analysis.py','handoff_transition_dictionary_analysis.py','handoff_frequency_dictionary_analysis.py','shrinking_dictionary_bitstream_analysis.py','opening_dictionary_tail_decode_analysis.py','repeat_grammar_analysis.py','program_synthesis_exact_slp.py','petri/NEW_MECHANISM_PRIOR_ART_20261024.md']
sources={str(R/p):sha(R/p) for p in newpaths};sources.update({str(OLD/p):sha(OLD/p) for p in oldpaths})
(H/'sources.json').write_text(json.dumps(dict(scope='Selected-file prior-art review, old code unexecuted, no global novelty claim',files=sources),indent=2)+'\n')
old=(R/'ledger.csv').read_bytes();assert old.endswith(b'\n')
assert 'N380' not in {r['id'] for r in csv.DictReader(io.StringIO(old.decode('utf-8-sig')))}
scope=('UserrequiredpriorartSEARCH-NOTREDO/construction1WITHDRAWNasnew/relatedN138N139N323N324N84located/exact41+41selectedrowrecipeNOTlocatedboundedreview/notnevertriedproof/NOoldornewfitting. '
       'Construction2generalvariablelengthALREADY N58N238fixedinventories; specificSHAREDORDEREDBPEmergegrammarNOTlocatedinreviewedrecords/notglobalnoveltyproof. '
       'OldBWT-MTF/shrinkingradix/CTrepeatSLP-distinctscope/read-onlyselectedsourcehashes/nooldcodeexec-logload. '
       'Mustinfermergesandretokenizewithfrozenrules/notarbitrary83strings/observed83NOTtotalvocab83/noautomaticnodouble-or-PTidentity. '
       'Fullsole1036unchanged/noCTstats-language-key-PT-exclusion-solution. ReportSHA256='+sha(H/'RESULTS.md'))
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\n').writerow(['N380','User-required construction prior-art review without rerunning two-row mechanisms','OBSERVED',scope,'experiments/construction_prior_art/RESULTS.md','Specific prior record can refine exact coverage; any BPE experiment requires separately frozen grammar/alphabet/boundary/recovery/control scope, not fixed-token failures as BPE exclusion or absence-in-review as global novelty'])
new=old+buf.getvalue().encode();(R/'ledger.csv').write_bytes(new);assert new.startswith(old)
p=R/'SHA256SUMS.txt';text,n=re.subn(r'[0-9a-f]{64}(  ledger\.csv)',hashlib.sha256(new).hexdigest()+r'\1',p.read_text());assert n==1
p.write_text(text,encoding='utf-8',newline='\n');print('Recorded N380; read-only review, no experiments rerun')
