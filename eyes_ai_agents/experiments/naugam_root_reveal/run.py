"""N1006 nested root-position reveal diagnostic, exposed N826 planted split."""
import importlib.util
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT / 'experiments/naugam_binary_cnf'

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

import sys
sys.path.insert(0, str(BASE))
experiment = load('previous', BASE / 'run.py')
runner = experiment.P
runner.HERE = runner.INPUT = HERE
src = json.loads((ROOT / 'experiments/naugam_eager_cnf/source.json').read_text())
meta = json.loads((BASE / 'control_meta.json').read_text())
image = json.loads((ROOT / 'experiments/naugam_painless/result.json').read_text())['image']
original = (BASE / 'control.cnf').read_bytes()
assert experiment.E.sha(BASE / 'control.cnf') == json.loads((BASE / 'known.json').read_text())['model_sha256']
header, body = original.split(b'\n', 1)
p, fmt, variables, clauses = header.split()
order = list(range(83))
random.Random(1006).shuffle(order)
records = []
for missing in ((12,) if "--calibrate12" in sys.argv else (32, 64)):
    pins = []
    for card in order[missing:]:
        pos = src['key'].index(card)
        bits = meta['primary'][meta['roots'][str(card)]]
        pins.extend(v if (pos >> j) & 1 else -v for j, v in enumerate(bits))
    cnf = HERE / 'partial.cnf'
    with cnf.open('wb') as f:
        f.write(b' '.join([p, fmt, variables, str(int(clauses)+len(pins)).encode()])+b'\n')
        f.write(body)
        f.write(b'\n')
        f.writelines(f'{v} 0\n'.encode() for v in pins)
    tag = f'hidden{missing}'
    rec = runner.invoke(image, tag, '/input/partial.cnf', 60, 105)
    result = dict(missing=missing, pins=pins, cnf_sha256=experiment.E.sha(cnf), status=rec['status'], seconds=rec['seconds'])
    assert rec['status'] in ('SATISFIABLE','UNKNOWN') and not rec['external_stop']
    if rec['status']=='SATISFIABLE':
        truth = experiment.I.literals(HERE / (tag+'.log'))
        _, count = experiment.I.check_clauses(cnf, truth)
        assert count == int(clauses)+len(pins)
        gate = experiment.physical(truth, meta, src)
        result.update(physical=gate, exact=gate['key']==src['key'], clauses_checked=count)
    records.append(result)
    (HERE/('calibrate12.json' if '--calibrate12' in sys.argv else 'result.json')).write_text(json.dumps(dict(records=records, key_sha256=src['key_sha256'], source_sha256=src['source_sha256'], base_sha256=experiment.E.sha(BASE/'control.cnf'), corpus_sha256=experiment.E.sha(ROOT/'data/corpus.json'), image=image, order=order), indent=2))
    print(tag, result['status'], result.get('exact'), result.get('physical',{}).get('passed'), flush=True)

