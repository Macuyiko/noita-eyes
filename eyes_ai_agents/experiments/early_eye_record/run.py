from hashlib import sha256
import json
from pathlib import Path
import re
import sys

here = Path(__file__).resolve().parent
root = here.parents[1]
source = root/"experiments/construction_sources/resources/A06_intro.bin"
raw = root/"data/raw/messages.txt"
corpus = root/"data/corpus.json"
sys.path.insert(0,str(root))
from eyes import parse_transcription

pattern = re.compile(r"Message (\d+) \((East|West) (\d+)\)")
def collect(text):
    panels = {}
    active = None
    for line in text.splitlines():
        line = line.strip()
        header = pattern.fullmatch(line)
        if header:
            index, side, number = header.groups()
            assert int(index) == len(panels)
            active = side[0]+number
            panels[active] = []
        elif active and re.fullmatch(r"[0-4]+5",line):
            panels[active].append(line)
        elif line:
            active = None
    return panels

record = collect(source.read_text(encoding="utf-8-sig"))
canonical = collect(raw.read_text(encoding="utf-8"))
assert record == canonical
full, _ = parse_transcription(raw)
assert full == json.loads(corpus.read_bytes())["full"]
assert sum(map(len,full.values())) == 1036
result = dict(
    glyph_rows={name:len(lines) for name,lines in record.items()},
    cells={name:len(values) for name,values in full.items()},
    sha256={str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest()
            for p in (source,raw,corpus,Path(__file__),root/"eyes.py")},
)
(here/"result.json").write_text(json.dumps(result,indent=2)+"\n")
print(result["glyph_rows"],sum(result["glyph_rows"].values()))
