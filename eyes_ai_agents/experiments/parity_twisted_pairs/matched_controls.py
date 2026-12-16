import hashlib
import json
from pathlib import Path
import run

HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    assert not (HERE/'matched_controls.json').exists()
    sources=[run.plant(740002+i) for i in range(2)]
    run.save('matched_sources.json',sources)
    fits=[]
    for i,s in enumerate(sources):
        fits.append(run.fit(f'matched{i}',s['maps'],list(range(68)),9,
                            [run.canonical([1]*6+[3]),run.canonical([1]*4+[5])],180,16))
    run.save('matched_controls.json',dict(fits=fits,sources_sha256=sha(HERE/'matched_sources.json'),
                                         script_sha256=sha(Path(__file__)),addendum_sha256=sha(HERE/'CONTROL_ADDENDUM.md')))


if __name__=='__main__':main()
