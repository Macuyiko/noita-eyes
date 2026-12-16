# Whole-corpus head counts for one shared clock deck

A shared 83-card cyclic deck needs **at least 53 read heads**
to reproduce the nine Eyes panels. Exact rank search rules
out every count through 52, an extension of the N166/N167
bound through 37. Full fitted replays use 61 heads with
the first cell included and 60 with it omitted.

| Reset | Proven minimum lower bound | Smallest replay found | Exact capped widths |
| --- | ---: | ---: | --- |
| Raw 0 | 53 | 61 | 53, 54 |
| Raw 1 | 53 | 60 | 53, 54 |

The replays use unnamed codes chosen from the corpus. There
is no minimum-support, language, or decryption claim for
these fitted charts. A second algorithm that branches on
head sets capped at 50 in both framings. It does not
independently certify the 50- or 52-head exclusions.

## The lack of adjacent duplicate symbols

If H is the set of available read heads, the ordered pair
`(h,h-1 mod 83)` reads the same card twice in a row. For
any H of size at least 53 there are at least
`2*53-83 = 23` such ordered pairs. The absence of
duplicates therefore cannot be automatic for all inputs in
this shared-cycle model. A compatible message set has to
avoid those head pairs. Both fitted witnesses avoid all of
their 41 doubling pairs, as required for replay.

## Exact search and cross-checks

Use one arbitrary chart of the 83 labels, one common reset
and one nonzero fixed rotation, normalized to step +1.
There are no plaintext alignment constraints. Each repeated
label c at time t needs head `q[c]-t mod 83`. The search
assigns different ranks q to different labels and tracks
the growing union of required heads. Future ranks that
already exceed the allowance cannot extend the branch.
When at most one new head can be used, the search enumerates
the possible extra head and uses exact matching.

The five selected labels, 64, 13, 60, 26 and 5, need
at least 40 heads on their own in either framing. Both
the native and independent array enumerations check all
41,977,440 normalized assignments. There is one assignment
at 40, none at 41, and 22 more at 42. Every one of these
23 candidates fails even before full rank matching because
some sixth or later label has no admissible rank. The
native search independently exhausts every tested width
through 52. Reflecting time and relabeling the full body
produces the same 52-head exclusion with a different
branch order.

Both exact implementations matched the full permutation
oracle on 80 tiny fixtures. The ranked solver returned
complete keys for 26- and 41-head shuffled-deck controls,
and the head-set solver returned one for the 26-head
control. The greedy witness search returned a weaker
62-head fit on the 41-head control. Its target witness
counts are therefore upper bounds only. The final audit
replayed all 1,036 and 1,027 modeled target outputs and
checked the serialized inputs and source hashes.

All data had already been exposed. Framing 1 starts at
raw position 1 in each full panel. All time residues are
relative to that reset. The exclusions apply to a single
83-cycle with one shared start. Multiple cycles, different
starting phases or decks, and content-dependent updates
are outside this search.

```text
uv run --no-project python -B experiments/clock_head_cover/run_cover.py
uv run --no-project python -B experiments/clock_head_cover/wider.py
uv run --no-project python -B experiments/clock_head_cover/stretch.py
uv run --no-project python -B experiments/clock_head_cover/final_scan.py
uv run --no-project python -B experiments/clock_head_cover/get_witness.py
uv run --no-project --with numpy==2.4.3 python -B experiments/clock_head_cover/audit_dense.py
uv run --no-project python -B experiments/clock_head_cover/rename.py
uv run --no-project python -B experiments/clock_head_cover/audit.py
```
