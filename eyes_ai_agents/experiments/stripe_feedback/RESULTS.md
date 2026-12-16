# Feedback across the 26-trigram stripes

This reversible stripe-feedback family needs **80 distinct input codes**
on the Eyes and on the label-renamed control, under either header
treatment. The search uses ciphertext only and allows adjacent doubles.

The documented formatting puts 26 trigrams in each complete stripe
of paired glyph rows. The model takes the first stripe as a visible
primer. If x is the eye in the stripe above at a fixed column offset,
z is the preceding eye within the current stripe, and y is the
current eye, decode

    input = q(y) - r*q(x) - s*q(z) modulo 83.

The boundary lateral term is zero. The parent column wraps within the
stripe, with an offset of minus one, zero, or plus one. The lateral
order is either left to right on every stripe or alternates by stripe.
A shortened last stripe starts at its actual end in reverse order.
The inverse recovers q(x) given y, z and the input because r is nonzero.
On a complete stripe, this recovers every previous column exactly
once. A shortened final stripe inverts only its referenced parents.
The external-first-cell sensitivity test keeps the physical geometry
and drops the nine equations that would use raw 0 as a parent.

The search enumerates each of 443 numeric, reciprocal and quinary
atlas charts from N1109 with all six geometries and all 82 × 83
coefficient settings. Scores are the number of distinct input codes.
The two fresh 37-code controls use different charts and scan rules.
The first seven panels recover the generating rule in each case.
The frozen rules decode all 182 reserved codes in each of W4/E5
combined, for 364 total across the controls. The controls do not
require universal no doubles or that the top stripes follow a rule.

The target is the complete, previously exposed 1,036-symbol corpus.
The 234 visible primer cells leave 802 modeled transitions, or 793
usable equations with the external-first-cell relaxation. The
label-renaming control preserves all ciphertext equality patterns
and the geometry. The independent audit reconstructs the stencil from
physical coordinates, checks the forward and reverse equations for
attaining keys, and scans all candidate keys again to certify the
support lower bounds. Input, key, code and result hashes are in the
JSON receipts. Coordinates are zero-based and header-inclusive.

This excludes input alphabets of size 79 or fewer for the specified
stripe rule and atlas. Feedback involving other geometric
relationships, arbitrary charts, and near-full homophonic alphabets
remains open. The score offers no decryption lead for the Eyes.
