# D30/rightS11: actual native UNSAT; full-length positive control exact recovery

N861 tests the second setting independently suggested in the community,
without changing N858's failed D33/S8 setting or its interpretation.

| Input | Native result | Resolution | Overall | Key/input validation |
|---|---|---:|---:|---|
| Actual1027 body cells | UNSAT | 75.146727s | 75.795s | no SAT model |
| Reencrypted850001 control1027 cells | SAT | 522.769174s | 523.518s | exact root/all1027 inputs |

Exact model p83/D30/rightS11/K41/common arbitrary reset root. Emit deck[h],
swap(h,(h+30)%83), rotate right11. No plaintext equalities, cribs, language,
root hints or initial numeric deck. First raw cell external is a hypothesis;
actual all1036 cells loaded/hash checked, raw[1:] all1027 fitted. No held-out
evaluation, forecast, significance test or blind historical recovery.

Same immutable N856/N858 encoder/oracle. Both625692vars2999630clauses/919states.
Control uses original850001 root/heads, newly reencrypted atD30/S11 before
fitting, no source selection. Exact panel lengths/prefix-path arrays match
actual; control all83 labels/no adjacent doubles. Every known control clause
and full physical deck state certified BEFORE either native search.
INPUTS.md distinguishes inherited unused N850 split metadata from full rows.

Pinned N825 Painless16Kissat4/Horde,16CPU32GiB,600native660outer limits on both
calls.16 workers launch13.78s/13.35s. Actual1420078conflicts1091921997props;
control31120518/19547006686. Both real search, clean terminal/noOOM/guard/
retry/option sweep. Concurrent N860 proof checker uses1CPU separately.

Independent audit PASS: exact row regeneration from original850001 key/inputs,
full83-label/no-double/length/prefix match, exact encoder bytes and immutable
prior-audit hashes, every2999630 known AND returned clause, all919 known AND
returned physical states, exact root/1027-head equality, CNF-only read-only mount,
limits/native logs/counters/image/terminal/hash checks. Native UNSAT alone is
solver evidence at this exact setting, not a checked-proof family exclusion.

The initial header-included model remains untested with this improved native
encoder. Different first inputs would change decks before the common body
opening; a body-reset negative does not cover that framing. Other parameter/
initialization choices remain open; no key/plaintext/language solution claimed.

Raw0-based/header-inclusive/half-open; all actual data previously exposed.
CorpusSHA2566daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Code/input/key/CNF/log/image hashes in result.json/audit.json. Verify without
restarting the native searches:

```text
uv.exe run --no-project python -B experiments/naugam_eyes_3011/check.py
```
