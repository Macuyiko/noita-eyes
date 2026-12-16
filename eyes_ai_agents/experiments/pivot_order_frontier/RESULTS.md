# Cross-panel order propagation: recovery gate failed

All four fresh controls645000..645003 reach the200000-node cap with no
witness. They report UNKNOWN at node200001 in1.567..1.644 seconds, not
60-second timeouts or exclusions. No actual Eyes charts were fitted,
no initial deck was recovered, and no reserve evaluation was reached.
No retries, larger caps, revised control seeds or post-result key
selection were used. N644's separate failed panel-by-panel test is intact.

The inference schedule now maintains symbolic card positions for every
training panel and one shared transitive initial-slot order. It computes
legal next orientations for every panel, rejects if any unfinished panel
has none, and advances the panel with fewest orientations, breaking ties
by least progress and panel index. This propagates common-reset evidence
before completing a single panel. It remains an exact finite DFS when
exhausted, but these large runs did not exhaust or supply proof trees.

Cipher premises are unchanged: supplied arbitrary pair chart;13 cards;
one common unknown initial deck; emit nonpivot i<j identities and apply
0<-i,i<-j,j<-0; all66 head pairs allowed; five static auxiliary inputs
leave cards unchanged. No plaintext ties, language, or smaller alphabet
are supplied. Common reset and the readout model are hypotheses.

Four fresh iid71-input physical sources use random charts and shared
initial decks. Training panels E1,W1,E2,E4,W4,E5 contain673 cells;
reserved W2,E3,W3 contain363. The first train witness would have been
frozen before reserve input decoding, with exact original reserve codes
required. None was found, so there is no prediction result. Supplying
the chart already grants information not recovered from the Eyes.

Independent audit exhausts4200 physical initial decks across84 small
cases at sizes3..5:29 positive and55 negative, all agreeing with recorded
decisions. Sixty cases are reused/exposed N644 oracle cases;24 are fresh
small physical positives. The audit independently regenerates4144 large
source outputs via inverse-position updates using the pinned independent
N644 physical auditor, checks source/input/key hashes, and decodes the
generating pair inputs. The four controls therefore have valid keys.
Large search trees were not saved or independently replayed; their
reported counters are runtime observations, not proof certificates.

All1036 target symbols are historically exposed and used only to obtain
panel lengths in this experiment. Raw zero-based/header-inclusive/
half-open convention. No actual key, chart, plaintext, language, or
historical mechanism is identified. A different inference formulation
would need a new calibrated test; this result supports no cipher-family
exclusion or claim that known-chart recovery is intrinsically impossible.

Commands:

```text
uv.exe run --no-project python -B experiments/pivot_order_frontier/run.py
uv.exe run --no-project python -B experiments/pivot_order_frontier/audit.py
```

Exact corpus, plan, producer and source-generator dependency hashes are
in result.json, together with source/input/key hashes. Receipt SHA256:
fc2d71fd476da043a73253143bda4971197812780c57326366ade2fe2f0a37af.
Independent audit SHA256:
5145ee65bbf142610b3f7bd3a21640d5124c3b46573e6fefac8841c634205185.
The independent physical-auditor hash is recorded in audit.json.
