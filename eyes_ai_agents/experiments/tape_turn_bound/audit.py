"""Verify the matching upper bounds and printable bitstream lower bounds."""

from collections import Counter
from hashlib import sha256
import itertools
import json
from pathlib import Path
import string

from run import CORPUS, HERE, P, sha


def transitions(word):
    return sum(a!=b for a,b in zip(word,word[1:]))


def physical(control,lengths):
    update=control["update"]
    assert sorted(update)==list(range(P))
    assert list(map(len,control["rows"]))==lengths
    flips=0
    source=control["text"]
    for i,(row,moves,root) in enumerate(zip(control["rows"],control["moves"],control["roots"])):
        tape=root[:]
        position=0
        assert tape[0]==row[0]
        bits="".join(format(ord(x),"08b") for x in (source[i:]+source[:i])*4)[:len(row)-1]
        assert moves==[1 if b==bits[0] else -1 for b in bits]
        for t,d in enumerate(moves,1):
            assert tape[(position+d)%P]==row[t]!=tape[(position-d)%P]
            tape[position]=update[tape[position]]
            position=(position+d)%P
        expected=sum(update[a]==b for a,b in zip(row,row[2:]))
        assert expected==transitions(moves)
        flips+=expected
    return flips


def lower_bound(case,rows,start):
    # Each of these alphabets has an explicit attaining word, and the
    # independent counting argument applies to every possible framing.
    seven={format(x,"07b") for x in range(32,127)}
    alnum={format(ord(x),"07b") for x in string.ascii_letters+string.digits+" "}
    eight={format(x,"08b") for x in range(32,127)}
    assert all("0" in w and "1" in w for w in seven)
    assert all("10" in w for w in alnum)
    assert all(w[0]=="0" and "1" in w for w in eight)
    for item in case["profile"]:
        name=item["name"]
        width=8 if name.startswith("ascii8") else 7
        blocks=[min((len(row)-start-1-offset)//width for offset in range(width)) for row in rows]
        assert min(blocks)>0 and blocks==item["groups"]
        total=0
        for n in blocks:
            if name=="ascii7_printable":
                target=n
                witness="".join(itertools.islice(itertools.cycle((format(63,"07b"),format(126,"07b"))),n))
            elif name=="ascii8_printable":
                target=2*n-1
                witness=format(32,"08b")*(n-1)+format(63,"08b")
            else:
                target=2*n-1
                witness=format(ord("x"),"07b")*n
            # Reverse both character order and bit order to preserve counts.
            if item["reverse"]:
                witness=witness[::-1]
            assert transitions(witness)==target
            total+=target
        assert item["minimum"]==total


def main():
    receipt=json.loads((HERE/"result.json").read_bytes())
    assert receipt["corpus_sha256"]==sha(CORPUS)
    assert receipt["source_sha256"]==sha(HERE/"run.py")
    eyes=list(json.loads(CORPUS.read_bytes())["full"].values())
    assert sum(map(len,eyes))==1036
    labels=receipt["renamed"]
    assert sorted(labels)==list(range(P))
    matched=[[labels[x] for x in row] for row in eyes]
    plant=receipt["control"]
    control_turns=physical(plant,list(map(len,eyes)))
    results={}
    for tag,case in receipt["results"].items():
        family,s=tag.split("_")
        start=int(s)
        rows={"eyes":eyes,"renamed":matched,"plant":plant["rows"]}[family]
        c=Counter((a,b) for row in rows for a,b in zip(row[start:],row[start+2:]))
        u=case["permutation"]
        assert sorted(u)==list(range(P))
        left,right=case["dual_rows"],case["dual_cols"]
        assert len(left)==len(right)==P
        assert all(left[a]+right[b]>=c[a,b] for a,b in itertools.product(range(P),repeat=2))
        value=sum(c[a,u[a]] for a in range(P))
        assert value==sum(left)+sum(right)==case["maximum"]
        lower_bound(case,rows,start)
        if family=="plant":
            assert value>=control_turns
        else:
            assert value==170
        results[tag]=value
    record=dict(status="PASS",results=results,control_turns=control_turns,
                checked_dual_inequalities=len(results)*P**2,
                result_sha256=sha(HERE/"result.json"),audit_sha256=sha(Path(__file__)),
                control_key_sha256=sha256(bytes(plant["update"])).hexdigest())
    (HERE/"audit.json").write_text(json.dumps(record,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(record,indent=2))


if __name__=="__main__":
    main()
