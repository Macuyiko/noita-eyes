"""Write the localization report from checked native verdicts, preserving caps."""
import json
from pathlib import Path

D=Path(__file__).resolve().parent


def main():
    b=json.loads((D/'boundary.json').read_bytes());a=json.loads((D/'boundary_audit.json').read_bytes());lo,hi=a['bracket'];assert [lo,hi]==b['bracket'];rows=[]
    for step in b['steps']:
        c=step['cases'];r=c['Eyes'];mismatch=', '.join(str(v['first_mismatch']) for v in r['witnesses']) or '—'
        rows.append(f"| {step['k']} | {r['status']} | {c['rename']['status']} | {c['plant0']['status']} / {c['plant1']['status']} | {r['totals'][-2]} / {r['skipped']} | {mismatch} |")
    point=(f'The first incompatible cumulative read is **W4[{67+hi}]**, paired with E5[{65+hi}].' if hi==lo+1 else f'The first incompatible cumulative read lies in **raw W4[{68+lo}:{68+hi})**; the exact cell is unresolved.')
    text=f'''# Where the raw-1 joint W4/E5 fit stops

**{lo} right-hand W4 cells can coexist with one physical key. By {hi}
cells, none can.** {point} This is a cumulative result with all 33 E5
right cells supplied. It does not identify an erroneous transcription,
a false individual plaintext tie, or a true trigger at any one cell.

| Right W4 cells supplied | Eyes | Global rename | Two plants | Capped / unvisited surviving-arm pairs on Eyes | First wrong raw index on returned Eyes key |
|---:|---|---|---|---:|---|
{chr(10).join(rows)}

Each probe starts with *all* private histories, not the 3,275 conditional
on the full W4 right word. It fits W4[68:68+k) only, yet always requires
the whole E5 continuation [66:99). Later W4 values are deliberately
absent from the search input. Projection candidates are validated by
solving for the 20 common opening heads, the 33 paired left reads, the
insertion, the E5 right word and one globally consistent 83-slot chart.
A positive stores an initial deck and its whole physical W4 continuation;
all such keys are independently replayed. A negative completes the whole
grid with no fit; a cap can provide neither an upper nor a lower bound.
Unvisited histories on SAT rows may be skipped simply because a witness
had already been found. The inherited endpoint at k=4 has an N1185
physical witness; k=33 is the full-grid negative in the companion report.

All material already exposed; no linguistic meaning is
assigned to read heads. Same Mongean, stride 37, width 37, common raw-1
deck and exact left head identity as the parent model. Codes and hashes
in `boundary.json`, `boundary_audit.json` and each compressed per-arm
receipt. Run `boundary.py`, `check_boundary.py` and `report_boundary.py`
with `uv run --no-project python -B` from here. See `BOUNDARY_PLAN.md`.
''';(D/'BOUNDARY_RESULTS.md').write_text(text,encoding='utf-8');print(point)


if __name__=='__main__':main()
