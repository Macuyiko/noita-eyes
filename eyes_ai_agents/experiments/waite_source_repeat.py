"""Usage: python waite_source_repeat.py WAITE_VOLUME_ONE.html MEAD_VOLUME_TWO.html"""
import hashlib
import json
import re
import sys
from pathlib import Path

from bs4 import BeautifulSoup


def fits_repeated_inputs(text, symbols):
    # Equal input substrings require bijectively related output substrings.
    for i in range(len(text)):
        for j in range(i + 1, len(text)):
            forward, reverse = {}, {}
            for a, b, x, y in zip(text[i:], text[j:], symbols[i:], symbols[j:]):
                if a != b:
                    break
                if forward.setdefault(x, y) != y or reverse.setdefault(y, x) != x:
                    return False
    return True


def inspect(path, symbols):
    raw = path.read_bytes()
    article = BeautifulSoup(raw, "html.parser").select_one("article")
    for tag in article.select("sup"):
        tag.decompose()
    windows = sentences = 0
    hits, sentence_hits = [], []
    paragraphs = []
    for paragraph in article.select("p"):
        text = paragraph.get_text().strip()
        flat = "".join(text.split())
        paragraphs.append(flat)
        for start in range(len(flat) - 66):
            windows += 1
            if flat[start+6:start+21] == flat[start+34:start+49]:
                hits.append(flat[start:start+67])
        for sentence in re.split(r"(?<=[.!?])\s+", text):
            flat = "".join(sentence.split())
            if len(flat) == 67:
                sentences += 1
                if flat[6:21] == flat[34:49]:
                    sentence_hits.append(flat)
    return dict(source_sha256=hashlib.sha256(raw).hexdigest(), paragraphs=len(paragraphs),
                windows=windows, sentences=sentences, hits=hits, sentence_hits=sentence_hits,
                full_repeat_pass=[text for text in hits if fits_repeated_inputs(text, symbols)])


if __name__ == "__main__":
    corpus = Path(__file__).resolve().parents[1] / "data" / "corpus.json"
    raw = corpus.read_bytes()
    panels = json.loads(raw)["full"]
    assert sum(map(len, panels.values())) == 1036
    symbols = panels["E1"][32:99]
    assert len(symbols) == 67
    sources = [inspect(Path(path), symbols) for path in sys.argv[1:]]
    assert len(sources) == 2 and any(t.startswith("Sublime") for t in sources[0]["full_repeat_pass"])
    print(json.dumps(dict(coordinates="raw0 E1[32:99), retrospective",
                          corpus_sha256=hashlib.sha256(raw).hexdigest(), sources=sources), indent=2))
