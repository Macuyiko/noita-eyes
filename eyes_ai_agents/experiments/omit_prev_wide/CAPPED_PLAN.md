# Retest the three narrow capped cases with full schedule propagation

Use the non-fork-limited schedule engine. Its N1215 width-37 dirty
control already passed. Retest the exact three remaining N1216
rules, with their certified one-cell startup allowance, unchanged
rank ties and corpus framing. Use three native workers, a 100-second
and 200-million-node cap per rule, and a 150-second outer cap. Keep
every earlier capped receipt. Replay any positive key independently.
