# Panel-by-panel initial-order search: recovery gate failed

All four fresh known-chart/common-reset controls644000..644003 reached
the200000-node cap without a witness. Reported statuses are UNKNOWN,
not exclusions. Each stopped on node200001 in0.157..0.173 seconds, well
before its60-second limit. No actual Eyes charts were fitted or excluded.
The frozen reserve evaluation was not reached. No extra budget or retries
were used, and the failed first-witness search was not repaired here.

The candidate is the thirteen-card two-varying-head pivot cipher: emit the
unordered identities at i<j, then0<-i,i<-j,j<-0. Five static auxiliary
inputs leave cards unchanged. The chart is supplied to the recovery
method; a single unknown initial deck is shared by all panels. No
plaintext equality or language is supplied, and all66 nonpivot head pairs
are allowed. Common reset is a hypothesis, not an established Eyes fact.

The method names card positions by their unknown initial slots, branches
on which emitted card occupies the left slot, and accumulates transitive
inequalities on initial slots. It rejects order cycles and any output
containing the current pivot identity. At panel boundaries it resets the
symbolic card locations while retaining the order constraints. A terminal
partial order can be sorted to obtain a concrete key. This version handles
one complete panel before the next, so constraints from later panels are
not propagated early. That is a possible scheduling weakness, not a
demonstrated explanation of the failure or proof another method will work.

Each fresh source has random pair/auxiliary labels, a random shared deck,
and iid inputs over66 pair heads and5 auxiliaries, with target lengths.
The frozen split was E1,W1,E2,E4,W4,E5 training673 cells and W2,E3,W3
reserve363 cells. Recovery required exact reserve input-code reproduction
from the first frozen key, not a compatibility fit on the reserve. None
of the four trials reached that stage. These are mechanical calibration
sources, not plaintext-language samples. No full arbitrary-chart recovery
or target prediction is demonstrated.

Independent audit enumerates all3000 initial decks for60 tiny cases at
sizes3..5; five have a witness and55 do not, agreeing with the recorded
search decisions. It regenerates all4144 physical source outputs through
identity-to-position updates, verifies source/input/key hashes, and
decodes all generating pair inputs under the supplied generating keys.
Thus the failed controls genuinely have solutions. The200000-node search
trees were not saved or independently replayed, so their counters are
runtime reports, not proof certificates. No exhaustion claim is made for
the large controls.

All1036 target symbols are loaded only to obtain lengths, and were already
exposed historically. Zero-based/header-inclusive/half-open coordinates.
No actual key, mechanism, language, plaintext or solution is established.

Commands:

```text
uv.exe run --no-project python -B experiments/pivot_order_recovery/run.py
uv.exe run --no-project python -B experiments/pivot_order_recovery/audit.py
```

Exact corpus, plan, producer, source/input/key hashes are in result.json.
Receipt SHA256:
0f430cdef8d40aab09ba30fe4c1363bc5d73782156c673532afa353af9d7e5ae.
Independent audit SHA256:
8a7fe14aa9fb9ff31eac61d2ffee7a49d443f362a6fa0a628595a0796ce97578.
