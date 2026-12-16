import itertools
import json
from collections import Counter
from pathlib import Path

here = Path(__file__).resolve().parent
panels = list(json.loads((here.parents[1] / "data/corpus.json").read_bytes())["full"].values())
saved = json.loads((here / "result.json").read_bytes())
labels = [panel[0] for panel in panels]
bodies = [panel[1:] for panel in panels]
frequency = {x: sum(body.count(x) for body in bodies) for x in range(83)}
first = {x: min((body.index(x) + 1 for body in bodies if x in body), default=138)
         for x in frequency}
groups = [
    tuple(itertools.combinations([x for x in frequency if frequency[x] == n], size))
    for n, size in Counter(frequency[x] for x in labels).items()
]
histogram = Counter(sum(first[x] for group in groupset for x in group)
                    for groupset in itertools.product(*groups))
assert saved["opening_labels"] == labels
assert saved["first_body_positions"] == [first[x] for x in labels]
assert saved["body_frequencies"] == [frequency[x] for x in labels]
assert saved["observed_score"] == sum(first[x] for x in labels)
assert saved["distribution"] == {str(k): v for k, v in histogram.items()}
print("PASS: direct enumeration reproduces all", sum(histogram.values()), "matched sets")
