"""Pre-fit source/input bindings and literal carrier recovery, no optimization."""
import numpy as np
from common import *
prep=read(OUT/'preparation.json');checks=[]
for f,h in prep['code'].items():assert sha(HERE/f)==h
for mode in MODES:
    for i in range(2):
        folder=OUT/mode/f'plant{i}';s=read(folder/'source.json');payload=read(folder/'input.json')
        assert len(s['raw_full_rows'])==9 and sum(map(len,s['raw_full_rows']))==1036
        assert s['initial_deck']==deck(s['deck_seed'],s['orientation'])
        codes=decode(s['raw_rows'],s['initial_deck']);assert codes==s['rank_codes']
        assert [[s['mapping'][c] for c in row] for row in codes]==s['plain']
        assert payload['raw_prefixes']==[r[:c] for r,c in zip(s['raw_rows'],prep['training_body_cuts'])]
        assert s['carrier_retries']==0 and not s['coverage_conditioning']
        checks.append(dict(mode=mode,plant=i,body_cells=sum(map(len,codes)),source_sha256=sha(folder/'source.json'),raw_coverage=s['raw_coverage'],rank_coverage=s['rank_coverage']))
jobs=[(m,n) for m in MODES for n in ['plant0','plant1','actual']+[f'control{i}' for i in range(16)]]
save(OUT/'data_preflight.json',dict(status='PASS_SOURCE_INPUT_ONLY',plants=checks,body_cells=sum(c['body_cells'] for c in checks),preparation_sha256=sha(OUT/'preparation.json'),phaseA_preflight_sha256=sha(HERE/'preflight.json'),benchmark_sha256=sha(HERE/'benchmark.json'),inputs={m+'/'+n:sha(OUT/m/n/'input.json') for m,n in jobs},sources={m+'/'+n:sha(OUT/m/n/'source.json') for m,n in jobs},models={f.name:sha(f) for f in (OUT/'models').iterdir()},code={f:sha(HERE/f) for f in ['PROTOCOL.md','PERF_PROTOCOL.md','cuda_environment.py','gpu.py','profile.cu','common.py','prepare.py','numerical.py','worker.py','run.py','data_preflight.py']}))
print('N113 pre-fit bindings/source roundtrip PASS8216cells. No optimization.')
