"""Extend the eight-case exact pilot to the untested wheel distances."""
from concurrent.futures import ProcessPoolExecutor,as_completed
import json
from pathlib import Path
from hashlib import sha256
from wheel_shared_scan import run,source,domain_file


if __name__ == '__main__':
    here = Path(__file__).parent
    files = [source,Path(__file__),domain_file,here/'wheel_shared_scan.py',here/'wheel_token_cnf.py']
    out = dict(results={},coordinates='all nine raw0:end and raw1:end; preexposed',
               hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files})
    result = Path(__file__).with_suffix('.json')
    with ProcessPoolExecutor(max_workers=12) as pool:
        jobs = [pool.submit(run,(d,s)) for d in range(1,42) if d not in (1,2,7,21,41) for s in (0,1)]
        for job in as_completed(jobs):
            key,record = job.result()
            out['results'][key] = record
            tmp = result.with_suffix('.partial')
            tmp.write_text(json.dumps(out))
            tmp.replace(result)
