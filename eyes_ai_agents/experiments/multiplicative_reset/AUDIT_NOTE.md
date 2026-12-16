The initial independent checker failed while verifying that synthetic paragraph
markers replaced source spaces. It iterated the JSON object keys alphabetically;
canonical result serialization sorts keys, while fixture prose was consumed in
the explicit canonical corpus.names order E1,W1,E2,W2,E3,W3,E4,W4,E5. The
checker must use that named sequence when advancing through the source prose.

check_initial.py preserves the failing checker. The sole correction is to loop
over corpus.names for source-offset reconstruction. No model, source, key,
carrier, fitter, selected map, gate, result artifact or budget was changed or
rerun. The corrected checker independently verifies the full source blocks,
paragraph-space positions, transforms, dense language models and all maps.
