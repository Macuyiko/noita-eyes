import hashlib
import json
from pathlib import Path
import time
import run as engine
import source

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    started = time.monotonic()
    panels = json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,panels.values())) == 1036
    old_sources = ROOT/'experiments/rank_recurrence/sources.json'
    sources = json.loads(old_sources.read_text())
    (HERE/'sources.json').write_text(json.dumps(sources,indent=2)+'\n')
    phases = []
    tasks = [('actual',panels,source.maps_for(panels))]+[(f'source_{j}',s['panels'],engine.integer(s['maps'])) for j,s in enumerate(sources)]
    paths = [ROOT/'data/corpus.json',old_sources,HERE/'PLAN.md',HERE/'search.py',HERE/'run.py',HERE/'fitter.py',
             HERE/'source.py',HERE/'codec.py',HERE/'rank_model.py',HERE/'rotation_helper.py',HERE/'calibration.py',HERE/'sources.json']
    frozen_hashes = {str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in paths}
    for name,rows,maps in tasks:
        phase = engine.phase(maps,rows,27,name,600,16,source.WINDOWS)
        phases.append({'name':name,'maps':maps,'phase':phase})
        assert all(sha(ROOT/p) == digest for p,digest in frozen_hashes.items())
        result = {'phases':phases,'seconds':time.monotonic()-started,'complete':len(phases)==3,
                  'scope':'POSITIVE_CONSTRUCTION_ONLY_NO_EXCLUSIONS','hashes':frozen_hashes}
        (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__ == '__main__':
    main()
