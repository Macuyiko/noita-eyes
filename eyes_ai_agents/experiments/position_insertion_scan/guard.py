"""Check the original and guarded scores against all 32 protected-path controls."""
import json
import subprocess

from run import HERE, ROOT, mask, native_base, decode, counts, sha


CONTROLS = ROOT / "experiments/short_lag_resync_audit/controls.json"


def evaluate(items, guard, old):
    names = list(items)
    flags = {name: [[x if i > guard else 0 for i, x in enumerate(row)] for row in mask(rows)]
             for name, rows in items.items()}
    lines = [str(len(names))]
    for name, rows in items.items():
        for row, keep in zip(rows[:7], flags[name][:7], strict=True):
            lines.append(" ".join(map(str, [len(row), *row, *keep])))
    output = subprocess.run(native_base(8, "/out/scan"), input="\n".join(lines)+"\n",
                            check=True, capture_output=True, text=True).stdout
    logfile = HERE / f"guard-{guard}.log"
    logfile.write_text(output, encoding="utf-8")
    summaries = {n: {"shortlist": []} for n in names}

    def replay(name, key):
        train, reserve = (lambda z: (counts(z[:7], flags[name][:7]),
                                      counts(z[7:], flags[name][7:])))(decode(items[name], key))
        return dict(key=key, score=sum(n*(n-1)//2 for n in train.values()),
                    transfer=sum(n*train[k] for k, n in reserve.items()))

    for line in output.splitlines():
        tag, i, *vals = line.split()
        name = names[int(i)]
        if tag == "count":
            summaries[name]["settings"], summaries[name]["top_ties"] = map(int, vals)
        else:
            a, b, k, value = map(int, vals)
            row = replay(name, [a, b, k])
            assert row["score"] == value
            summaries[name]["shortlist"].append(row)
    print(guard, "eyes", summaries["eyes"]["shortlist"][0], "plant",
          summaries["plant"]["shortlist"][0], "controls max",
          [max(s["shortlist"][0][k] for n, s in summaries.items() if n.startswith("control"))
           for k in ("score", "transfer")], flush=True)
    return dict(cases=summaries, previous=replay("eyes", old), log_sha256=sha(logfile.read_bytes()))


def main():
    before = (HERE / "result.json").read_bytes()
    first = json.loads(before)["cases"]
    raw_controls = CONTROLS.read_bytes()
    native_controls = json.loads(raw_controls)
    panels = ["E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5"]
    items = {"eyes": first["eyes-0"]["rows"], "plant": first["plant-0"]["rows"]}
    assert [c["seed"] for c in native_controls] == list(range(770000, 770032))
    items.update({f"control-{c['seed']}": [c["full"][n] for n in panels] for c in native_controls})
    old = first["eyes-0"]["shortlist"][0]["key"]
    cases = {str(guard): evaluate(items, guard, old) for guard in (0, 30)}
    out = dict(result_sha256=sha(before), controls_sha256=sha(raw_controls), cases=cases,
               producer_sha256=sha((HERE / "guard.py").read_bytes()))
    (HERE / "guard.json").write_text(json.dumps(out, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
