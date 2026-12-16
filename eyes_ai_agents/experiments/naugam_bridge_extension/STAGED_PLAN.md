# Staged full-W1 recovery

Use the all26 physical policy. Starting with the longest
frozen-flank completion, fit [24:103), then [12:103), then
[0:103), with the deck centered at absolute raw40 in all
cases. Use each solved stage's center deck only as the
next hint. If a stage times out, retain the last valid
hint. Use the same 75-second exact physical solve per
stage. After a successful stage, freeze its deck to check
the earlier prefix by inverse decoding and, if it reaches
raw0, test all other panels from that initial deck.
The final stage is a full-panel decision. This is exposed
data, with no key text mapping or blind predictions.
