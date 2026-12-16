# Free panel resets for the affine hidden tracker

Use the same tracker after raw position 1, but let each panel
start with its own hidden coordinate. This gives one additional
linear term a^(t-1) times the reset. For each of the five a
values and six charts, solve the resulting zero/nonzero
conditions modulo five. Use both entry conventions with
the main windows plus repeat-only Caboose. One worker and
six seconds per case. Do not search full-gap variants here.
Replay each surviving state assignment and check the
forced code merges independently. Test a known reversible
tracker plant and both decoding conditions. All windows
already exposed, no plaintext prediction.
