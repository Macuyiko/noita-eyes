# Carrier skip: failed gate, then a concrete decoding ambiguity

No actual Eyes state search or control state search ran. Both synthetic searches
ended UNKNOWN_WITNESS_CAP after128 valid paths each. This is neither a completed
state enumeration nor an exclusion of the model for Noita. No budget expansion,
retry, replacement plants or changed model followed evaluation.

| Plant | Roots completely processed before stop | DFS nodes | Inner seconds | Status |
|---|---:|---:|---:|---|
| 0 | 13875952 | 21880296 | 4.9796011 | UNKNOWN_WITNESS_CAP |
| 1 | 24764113 | 39055604 | 8.9318481 | UNKNOWN_WITNESS_CAP |

The registered gate required a complete compatible search followed by exact
private-key and33-digit suffix recovery. UNKNOWN does not pass that gate.
Actual/control are explicitly UNRUN_GATE, with no corresponding output files.

## Post-evaluation mathematical observation, same unchanged model

Saved paths are not merely different floating-point approximations. Independent
source-Schrage replay confirms all256 native66-cell prefix witnesses. A compact
collision extracted from the saved SYNTHETIC plant0 paths is:

initial generator state1667099178, previous emitted value64;

| Eligible-ordinal inputs | Emitted values | Ending generator state |
|---|---|---:|
| 25,14 | 51,54 | 1413697479 |
| 30,10 | 51,54 | 1413697479 |

Both inputs obey the tested1..30 rule. Same starting state/history, different
two-symbol inputs, identical output and identical ending state: any identical
suffix inputs therefore give identical further output too. This proves that the
registered rule is not injective over the full30-choice input alphabet, even
with a known starting state. It is a standalone counterexample, not a Noita
plaintext or a change of the failed search into successful recovery.

The example is selected after evaluation for compactness among the saved paths;
no global minimality claim. Its synthetic output interval is[59:62), including
the starting output, NOT canonical Eyes coordinates. collision.json records the
exact witness, and audit.py independently replays both two-step inputs. This
does not exclude smaller/restricted input codebooks, language-assisted selection,
different repeat policies or all PRNG-based ciphers. No such repair was fitted.

## Validation and scope

Before full searches,16 tiny full-state cases were compared with independent
breadth-first propagation (10compatible,6incompatible),1000 production arithmetic
states checked against source Schrage, and all83 output-bin boundaries checked.
After a small work-quota guard edit BEFORE full searches, those preflights were
rerun before freezing and launching. freeze.json is the authoritative final code
and input snapshot; inputs.json retains its earlier preparation-time metadata.
No search code was changed after full search began. audit.py was added afterward
and records its own hash; it is not claimed to be a prelaunch audit implementation.

The final audit checks frozen code/input/private/runtime/source hashes, terminal
process return codes, all256 saved paths, both actual/control UNRUN records and
the compact collision. It does NOT independently rerun or certify completion of
the interrupted production enumerations. The parent finished with exit0; both
workers were terminal. Sole full1036 corpus was loaded and hash-pinned; actual
prefix E1[0:66] was prepared but not searched, and no real suffix was evaluated.
Source generation is conditional PM16807/normal positive states/exact published
double scaling plus the NEW speculative eligible-skip rule, not an established
historical Noita pipeline. The published source was inspected, not executed.

The noninjectivity is a reason to park this exact30-choice rule as a standalone
decodable cipher, not to begin another optimizer/benchmark programme. The Eyes
remain unsolved; no key, language, plaintext or Noita compatibility is claimed.
