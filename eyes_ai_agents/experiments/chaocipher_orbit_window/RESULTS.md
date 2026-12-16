**Superseded coverage proof.** N544 omitted the relative left/right rotation. The original unread positions are invalid. See ../chaocipher_frame_correction/RESULTS.md for the corrected exclusion.

# Fixed read coverage closes all nine capped cases

The W1 interior-window pass reached its cap for all nine
cases. Each right occupancy had a single rotational orbit.

A separate invariant excludes all nine. In absolute circle
coordinates, each selected right card makes a move whose
affected arc contains only inactive cards. The four active
read locations are therefore fixed. The left update touches
only clockwise offsets 1 through 41 from the read location.
A slot outside all those arcs and all four read locations
can never emit its initial card. Each capped arrangement
has five to seven such slots, while the nine raw1 panel
bodies collectively use all 83 eyes.

An independent position-closure audit reconstructs the
literal move permutations for all 66 safe quadruples and
finds that 36 have unreadable slots. The full-exposure
ciphertext audit uses no plaintext equality assumptions.
The proof requires a shared initial left deck. It does not
exclude separately reset decks by coverage alone.

Combined with N540 through N543, the tested fixed left
move and right index-2 extraction are excluded at every
right reinsertion slot 27 through 81 under shared reset
and universal no doubles. The outer slots 1 through 26
and 82 remain outside that combined exclusion.
