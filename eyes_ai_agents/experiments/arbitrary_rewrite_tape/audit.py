"""Verify the turn clause and show what the true routes determine directly."""

from hashlib import sha256
import itertools
import json
from pathlib import Path

from run import CAP, CORPUS, HERE, P, sha


def short_clauses():
    checked = 0
    for n in (3,4,5):
        for u in itertools.permutations(range(3)):
            for root in itertools.product(range(3),repeat=n):
                for directions in itertools.product((-1,1),repeat=4):
                    cursor=0
                    tape=list(root)
                    trace=[tape[cursor]]
                    for d in directions:
                        target,other=(cursor+d)%n,(cursor-d)%n
                        if tape[target]==tape[other]:
                            break
                        tape[cursor]=u[tape[cursor]]
                        cursor=target
                        trace.append(tape[cursor])
                    else:
                        a,b,c,d,e=trace
                        assert u[b]!=d or u[a]==c or u[c]==e or u[a]==e
                        checked+=1
    return checked


def verify_paths(plant):
    fixed={}
    update=plant["update"]
    assert sorted(update)==list(range(P))
    back=[update.index(i) for i in range(P)]
    for panel,(row,initial,word) in enumerate(zip(plant["rows"],plant["tapes"],plant["moves"])):
        assert len(word)==len(row)-1 and word[0]==1
        assert sorted(initial)==list(range(P))
        state=initial[:]
        site=0
        past={0:(0,row[0])}
        assert state[site]==row[0]
        for t,d in enumerate(word,1):
            outgoing=row[t]
            assert state[(site+d)%P]==outgoing and state[(site-d)%P]!=outgoing
            state[site]=update[state[site]]
            site=(site+d)%P
            if panel<7 and site in past:
                i,x=past[site]
                assert update[x]==outgoing
                fixed[x]=min(fixed.get(x,[t+1,panel,i,t,outgoing]),[t+1,panel,i,t,outgoing])
            past[site]=(t,outgoing)
        for d in reversed(word):
            site=(site-d)%P
            state[site]=back[state[site]]
        assert site==0 and state==initial
    assert len(fixed)==P
    horizon=max(edge[0] for edge in fixed.values())
    by_48=sum(v[0]<=48 for v in fixed.values())
    return horizon,by_48,fixed


def check_limit(cases):
    assert [case["shard"] for case in cases]==list(range(16))
    assert all(case["status"]==-1 and case["nodes"]==CAP+1 for case in cases)


def main():
    raw=json.loads((HERE/"result.json").read_bytes())
    synch=json.loads((HERE/"interleaved.json").read_bytes())
    diagnostic=json.loads((HERE/"oracle.json").read_bytes())
    assert raw["corpus_sha256"]==sha(CORPUS)
    assert raw["source_sha256"]==sha(HERE/"run.py")
    assert raw["native_sha256"]==sha(HERE/"search.cpp")
    assert raw["bin_sha256"]==sha(HERE/"search")
    assert synch["source_sha256"]==sha(HERE/"interleaved.py")
    assert synch["native_sha256"]==sha(HERE/"interleaved.cpp")
    assert synch["binary_sha256"]==sha(HERE/"interleaved")
    assert diagnostic["source_sha256"]==sha(HERE/"oracle.py")
    assert synch["prior_sha256"]==diagnostic["result_sha256"]==sha(HERE/"result.json")
    assert raw["gate"] is synch["gate"] is False and raw["result"]==synch["actual"]=={}
    lengths=list(map(len,json.loads(CORPUS.read_bytes())["full"].values()))
    assert sum(lengths)==1036 and raw["budget_per_shard"]==CAP
    output=[]
    for p,record in zip(raw["plants"],diagnostic["cases"],strict=True):
        assert record["seed"]==p["seed"] and list(map(len,p["rows"]))==lengths
        assert record["train_sizes"]==record["full_sizes"]=={"1":83}
        assert record["supported_rows"]==[[x] for x in p["update"]]
        assert record["alternative"] is None
        check_limit(p["search"])
        branches=synch["plants"][str(p["seed"])]
        check_limit(branches)
        horizon,by_48,fixed=verify_paths(p)
        output.append(dict(seed=p["seed"],horizon=horizon,by_48=by_48,coordinates=fixed,
                           total_training_moves=sum(lengths[:7])-7,
                           max_interleaved_moves=max(r["depth"] for r in branches),
                           planted_key_sha256=sha256(bytes(p["update"])).hexdigest()))
    light=[(x["horizon"],x["by_48"],x["max_interleaved_moves"]) for x in output]
    print("oracle horizon, known by cell 48, native accepted moves",light)
    audited=dict(status="PASS",targets_run=False,controls=output,trial_clauses=short_clauses(),
                 script_sha256=sha(Path(__file__)),
                 receipts={p:sha(HERE/p) for p in ("result.json","interleaved.json","oracle.json")})
    (HERE/"audit.json").write_text(json.dumps(audited,separators=(",",":")),encoding="utf-8")
    print("physical clause checks",audited["trial_clauses"])


if __name__=="__main__":
    main()
