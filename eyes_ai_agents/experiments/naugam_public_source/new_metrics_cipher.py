#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cipher engine for Universal Deck Cipher with surjection variants.
Handles encryption, deck operations, and variant generation.
"""

import random
from dataclasses import dataclass
from typing import Dict, List, Callable, Optional
from config import DECK_SIZE
from surjection import all_specs, SurjectionSpec

# =============================================================================
# CIPHER PARAMETERS AND VARIANTS
# =============================================================================

@dataclass
class CipherParams:
    """All random parameters needed for encryption."""
    mapping: Dict[str, List[int]]  # Letter to deck position(s)
    anchor: int                     # Anchor card
    per_letter_pivot_deltas: Optional[Dict[str, int]]  # Per-letter pivot deltas
    per_letter_rotation_deltas: Dict[str, int]  # Per-letter rotation deltas

@dataclass
class Variant:
    homophonic: bool
    idx_origin: str
    change_pivot_idx: int  # Index into CHANGE_PIVOTS
    pivot_action: str
    post_rotate_idx: int   # Index into POST_ROTATE_RANGES
    surj_idx: int
    # all other fields (homophonic, etc.) stay but are ***constant***

# =============================================================================
# DECK OPERATIONS AND HELPER FUNCTIONS
# =============================================================================

def mod(x: int) -> int:
    """Modular arithmetic helper."""
    return int(x % DECK_SIZE)

def idx_origin_start(deck: List[int], anchor: int, idx: int) -> int:
    """Index origin from start of deck."""
    return int(idx % DECK_SIZE)

def idx_origin_anchor(deck: List[int], anchor: int, idx: int) -> int:
    """Index origin from anchor position in deck."""
    anchor_pos = deck.index(anchor)
    return int((anchor_pos + idx) % DECK_SIZE)

IDX_ORIGINS = {
    "start": idx_origin_start,
    "anchor": idx_origin_anchor,
}

# =============================================================================
# CHANGE PIVOT FUNCTIONS
# =============================================================================

# Metadata for change pivots
CHANGE_PIVOT_META = []

def make_change_pivot_func(pivot_type: str, delta_range: List[int]) -> Callable:
    """Create change pivot function based on type and delta range."""
    if pivot_type == "individual_shift":
        return lambda deck, sel_idx, letter, rng, anchor, delta_map: mod(sel_idx + delta_map[letter])
    elif pivot_type == "individual_start":
        return lambda deck, sel_idx, letter, rng, anchor, delta_map: int(delta_map[letter])
    elif pivot_type == "anchor_choice":
        return lambda deck, sel_idx, letter, rng, anchor, delta_map: mod(deck.index(anchor) + delta_map[letter])
    else:
        raise ValueError(f"Unknown pivot type: {pivot_type}")

# Generate all change pivot variants (exactly 15) - simplified to 3 types
CHANGE_PIVOTS = {}
pivot_idx = 0

# # 1. Individual shift: various delta ranges (6 variants)
# for delta_range in [[0], [1], [2], [0, 1], [1, 2], [0, 1, 2]]:
#     CHANGE_PIVOTS[pivot_idx] = make_change_pivot_func("individual_shift", delta_range)
#     CHANGE_PIVOT_META.append({'type': 'individual_shift', 'delta_range': delta_range})
#     pivot_idx += 1

# 2. Individual start: various position ranges (3 variants)  
for delta_range in [[0]]: #, [0, 82], [0, 1, 2]
    CHANGE_PIVOTS[pivot_idx] = make_change_pivot_func("individual_start", delta_range)
    CHANGE_PIVOT_META.append({'type': 'individual_start', 'delta_range': delta_range})
    pivot_idx += 1

# # 3. Anchor choice: various offset ranges (6 variants)
# for delta_range in [[0], [1], [2], [0, 1], [1, 2], [0, 1, 2]]:
#     CHANGE_PIVOTS[pivot_idx] = make_change_pivot_func("anchor_choice", delta_range)
#     CHANGE_PIVOT_META.append({'type': 'anchor_choice', 'delta_range': delta_range})
#     pivot_idx += 1

# # Ensure we have exactly 15 variants
# if pivot_idx != 15:
#     raise RuntimeError(f"Expected 15 change pivot variants, got {pivot_idx}")

# =============================================================================
# PIVOT ACTIONS
# =============================================================================

def pop_insert_action(deck, sel_idx, pivot_idx):
    """Pop and insert action."""
    sel_idx = int(sel_idx)
    pivot_idx = int(pivot_idx)
    
    # Defensive bounds checking
    sel_idx = max(0, min(sel_idx, len(deck) - 1))
    pivot_idx = max(0, min(pivot_idx, len(deck)))
    
    card = deck.pop(sel_idx)
    deck.insert(pivot_idx, card)

def swap_action(deck, sel_idx, pivot_idx):
    """Swap action."""
    sel_idx = int(sel_idx)
    pivot_idx = int(pivot_idx)
    
    # Defensive bounds checking
    sel_idx = max(0, min(sel_idx, len(deck) - 1))
    pivot_idx = max(0, min(pivot_idx, len(deck) - 1))
    
    deck[sel_idx], deck[pivot_idx] = deck[pivot_idx], deck[sel_idx]

def cyclic_shift_action(deck, sel_idx, pivot_idx):
    """Cyclic shift action - robust implementation."""
    sel_idx = int(sel_idx)
    pivot_idx = int(pivot_idx)
    
    # Defensive bounds checking
    sel_idx = max(0, min(sel_idx, len(deck) - 1))
    pivot_idx = max(0, min(pivot_idx, len(deck) - 1))
    
    if sel_idx == pivot_idx:
        return  # No shift needed
    
    # Extract the segment to shift
    if sel_idx < pivot_idx:
        # Extract segment from sel_idx to pivot_idx (inclusive)
        segment = deck[sel_idx:pivot_idx + 1]
        # Rotate right (last element moves to front)
        if len(segment) > 1:
            rotated = [segment[-1]] + segment[:-1]
            # Put back into deck
            deck[sel_idx:pivot_idx + 1] = rotated
    else:
        # Extract segment from pivot_idx to sel_idx (inclusive)
        segment = deck[pivot_idx:sel_idx + 1]
        # Rotate left (first element moves to end)
        if len(segment) > 1:
            rotated = segment[1:] + [segment[0]]
            # Put back into deck
            deck[pivot_idx:sel_idx + 1] = rotated

PIVOT_ACTIONS = {
    "pop_insert": pop_insert_action,
    "swap": swap_action,
    "cyclic_shift": cyclic_shift_action,
}

# =============================================================================
# POST ROTATION RANGES
# =============================================================================

# Post-rotation ranges - all treated as individual choices
POST_ROTATE_RANGES = {
    0: [0],
    1: [1], 
    2: [0, 1],
    3: [1, 2],
    4: [0, 1, 2],
}

# global list
SURJ_SPECS = all_specs()

# =============================================================================
# VARIANT GENERATION
# =============================================================================

def generate_all_variants() -> List[Variant]:
    """Generate all cipher variants based on surjection specs."""
    return [Variant(
        homophonic     = False,
        idx_origin     = "start",
        change_pivot_idx = 0,      # individual_start (auto)
        pivot_action   = "swap",
        post_rotate_idx= 1,
        surj_idx       = i
    ) for i in range(len(SURJ_SPECS))]

def create_cipher_params(rng: random.Random, variant: Variant, alphabet: str) -> CipherParams:
    """Create all random cipher parameters for one iteration."""
    spec = SURJ_SPECS[variant.surj_idx]
    mapping, per_letter_pivot_deltas = spec.build(alphabet, rng)
    
    # Generate anchor
    anchor = rng.randint(0, 82)
    
    # Generate per-letter rotation deltas
    rotation_range = POST_ROTATE_RANGES[variant.post_rotate_idx]
    per_letter_rotation_deltas = {ch: rng.choice(rotation_range) for ch in alphabet}
    
    return CipherParams(
        mapping=mapping,
        anchor=anchor,
        per_letter_pivot_deltas=per_letter_pivot_deltas,
        per_letter_rotation_deltas=per_letter_rotation_deltas,
    )

# =============================================================================
# ENCRYPTION FUNCTION
# =============================================================================

def encrypt(plaintext: str,
            cipher_params: CipherParams,
            variant: Variant,
            rng: random.Random) -> List[int]:
    """
    Encrypt plaintext using the specified variant and cipher parameters.

    For homophonic variants the internal letter-state is **re-initialised for
    every call**, so no state bleeds from one session into the next.
    """
    deck  = list(range(DECK_SIZE))
    cipher = []

    mapping  = cipher_params.mapping
    anchor   = cipher_params.anchor
    pivotΔ   = cipher_params.per_letter_pivot_deltas
    rotΔ     = cipher_params.per_letter_rotation_deltas

    # Local (per-call) round-robin indices  ←─ Fix #2
    hom_state = {ch: 0 for ch in mapping}

    idx_origin_fn   = IDX_ORIGINS[variant.idx_origin]
    change_pivot_fn = CHANGE_PIVOTS[variant.change_pivot_idx]
    pivot_action_fn = PIVOT_ACTIONS[variant.pivot_action]

    for ch in plaintext:
        if ch not in mapping:
            raise ValueError(f"char {ch!r} not in alphabet")

        # ----- select deck position ------------------------------------------
        pos_list = mapping[ch]
        idx      = pos_list[hom_state[ch]]             # round-robin
        hom_state[ch] = (hom_state[ch] + 1) % len(pos_list)

        sel_idx  = idx_origin_fn(deck, anchor, idx) % DECK_SIZE
        sel_card = deck[sel_idx]
        cipher.append(sel_card)

        # ----- mutate deck ---------------------------------------------------
        pivot_idx = change_pivot_fn(deck, sel_idx, ch, rng, anchor, pivotΔ) % DECK_SIZE
        pivot_action_fn(deck, sel_idx, pivot_idx)

        r = rotΔ[ch] % DECK_SIZE
        if r:
            deck = deck[r:] + deck[:r]

    return cipher

# Generate all variants at module level
ALL_VARIANTS = generate_all_variants()