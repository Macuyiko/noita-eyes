"""Recorder repair only; no scientific matching/model/selection change."""
from pathlib import Path
HERE=Path(__file__).resolve().parent
source=(HERE/'run.py').read_text()
changes=[('started=time.monotonic();OUT.mkdir();available=masks()',"started=time.monotonic();assert OUT.is_dir() and not any(OUT.iterdir());available=masks()"),
    ("example=next(c for c in constructions if 'mapping' in c)","example=next((c for c in constructions if 'mapping' in c),dict(mapping=[0]*60,alphabet_size=1));assert validity(example['mapping'],available)['total']"),
    ("save(OUT/'report.json',report);print", "report['completion_script_sha256']=sha(HERE/'record_completed.py');report['repair_note']='OriginalStopIterationonnegativeguard;unchangedgreedyreplayed;constant1colorvalidatorfixtureonly/noextraalphabettrial.';save(OUT/'report.json',report);print")]
for before,after in changes:assert source.count(before)==1;source=source.replace(before,after)
exec(compile(source,str(HERE/'run.py'),'exec'),{'__file__':str(HERE/'run.py'),'__name__':'__main__'})
