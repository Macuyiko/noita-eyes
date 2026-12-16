# Frozen W1 bridge flanks

The three physical bridge fits are now frozen. Independently
replay their recorded heads on the exact raw W1 span. Run
deterministic inverse decoding from the deck at raw 40
toward raw 0, and forward decoding from raw 96 to the end
of W1. Stop each direction at its first out-of-window card.
No refitting. This retrospective diagnostic uses previously
exposed W1 cells. Verify the inverse on the known planted
deck and input sequence.
