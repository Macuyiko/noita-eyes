import time
import numpy as np
from itertools import combinations
from numba import njit, boolean, int32, uint64
from tqdm import tqdm

# === OPTIMIZED SOLVER CODE ===

N_SLOTS = 83
DTYPE = np.uint64
N_WORDS = 2  # 128 bits covers 0-127 >= 83

@njit(inline='always')
def set_bit(arr, row, bit):
    """Set bit in bitset array."""
    word = bit >> 6  # // 64
    offset = bit & 63  # % 64
    arr[row, word] |= np.uint64(1) << np.uint64(offset)

@njit(inline='always')
def clear_bit(arr, row, bit):
    """Clear bit in bitset array."""
    word = bit >> 6
    offset = bit & 63
    arr[row, word] &= ~(np.uint64(1) << np.uint64(offset))

@njit(inline='always')
def test_bit(arr, row, bit):
    """Test if bit is set in bitset array."""
    word = bit >> 6
    offset = bit & 63
    return (arr[row, word] & (np.uint64(1) << np.uint64(offset))) != 0

@njit(inline='always')
def clear_all_bits(arr, bit):
    """Clear bit across all rows."""
    word = bit >> 6
    offset = bit & 63
    mask = ~(np.uint64(1) << np.uint64(offset))
    for row in range(N_SLOTS):
        arr[row, word] &= mask

@njit(inline='always')
def has_any_bits(arr, row):
    """Check if row has any bits set."""
    return arr[row, 0] != 0 or arr[row, 1] != 0

@njit(inline='always')
def has_bit_anywhere(arr, bit):
    """Check if bit is set in any row."""
    word = bit >> 6
    offset = bit & 63
    mask = np.uint64(1) << np.uint64(offset)
    for row in range(N_SLOTS):
        if (arr[row, word] & mask) != 0:
            return True
    return False

@njit(inline='always')
def copy_deck(dst, src):
    """Copy deck efficiently."""
    for i in range(N_SLOTS):
        for j in range(N_WORDS):
            dst[i, j] = src[i, j]

@njit(inline='always')
def or_decks(dst, src):
    """Bitwise OR of decks."""
    for i in range(N_SLOTS):
        for j in range(N_WORDS):
            dst[i, j] |= src[i, j]

@njit(inline='always')
def swap_rows(deck, i, j):
    """Swap two rows in deck."""
    for k in range(N_WORDS):
        temp = deck[i, k]
        deck[i, k] = deck[j, k]
        deck[j, k] = temp

@njit(cache=True)
def init_identity_deck():
    """Create identity deck where each card is in its own slot."""
    deck = np.zeros((N_SLOTS, N_WORDS), dtype=DTYPE)
    for i in range(N_SLOTS):
        set_bit(deck, i, i)
    return deck

@njit(cache=True)
def sweep_deck(deck):
    """Check deck validity - returns False if impossible."""
    # Check for empty slots
    for s in range(N_SLOTS):
        if not has_any_bits(deck, s):
            return False
    
    # Check for missing cards
    for card in range(N_SLOTS):
        if not has_bit_anywhere(deck, card):
            return False
    
    return True

@njit(cache=True)
def advance_one(deck, card, rot, a1, a2, a3, buf1, buf2, buf3, new_deck):
    """Process one plaintext letter with reused buffers."""
    # Clear output deck
    for i in range(N_SLOTS):
        for j in range(N_WORDS):
            new_deck[i, j] = 0
    
    # Find all slots where the card currently exists
    for s in range(N_SLOTS):
        if not test_bit(deck, s, card):
            continue
            
        # Scenario 1: use anchor1
        copy_deck(buf1, deck)
        clear_all_bits(buf1, card)
        set_bit(buf1, s, card)
        swap_rows(buf1, s, a1)
        or_decks(new_deck, buf1)
        
        # Scenario 2: use anchor2
        copy_deck(buf2, deck)
        clear_all_bits(buf2, card)
        set_bit(buf2, s, card)
        swap_rows(buf2, s, a2)
        or_decks(new_deck, buf2)
        
        # Scenario 3: use anchor3
        copy_deck(buf3, deck)
        clear_all_bits(buf3, card)
        set_bit(buf3, s, card)
        swap_rows(buf3, s, a3)
        or_decks(new_deck, buf3)
    
    # Apply rotation
    if rot == 0:
        return True
    
    # Rotate left by rot positions
    copy_deck(buf1, new_deck)
    for i in range(N_SLOTS):
        for j in range(N_WORDS):
            new_deck[i, j] = 0
    
    for i in range(N_SLOTS):
        new_pos = (i - rot) % N_SLOTS
        for j in range(N_WORDS):
            new_deck[new_pos, j] = buf1[i, j]
    
    return True

@njit(cache=True)
def parallel_step(deck1, deck2, card1, card2, rot, a1, a2, a3, 
                 buf1, buf2, buf3, new_deck1, new_deck2):
    """Handle equality observation with reused buffers."""
    # Find valid slots where both cards can be
    valid_found = False
    
    # First pass: check if any valid slots exist
    for i in range(N_SLOTS):
        if test_bit(deck1, i, card1) and test_bit(deck2, i, card2):
            valid_found = True
            break
    
    if not valid_found:
        return False
    
    # Filter decks to only allow cards in valid slots
    for i in range(N_SLOTS):
        if not (test_bit(deck1, i, card1) and test_bit(deck2, i, card2)):
            clear_bit(deck1, i, card1)
            clear_bit(deck2, i, card2)
    
    # Sweep decks
    if not sweep_deck(deck1) or not sweep_deck(deck2):
        return False
    
    # Advance both decks
    if not advance_one(deck1, card1, rot, a1, a2, a3, buf1, buf2, buf3, new_deck1):
        return False
    if not advance_one(deck2, card2, rot, a1, a2, a3, buf1, buf2, buf3, new_deck2):
        return False
    
    # Copy results back
    copy_deck(deck1, new_deck1)
    copy_deck(deck2, new_deck2)
    
    return True

@njit(cache=True)
def simulate_two_sets(rot, a1, a2, a3, set1_A1, set1_A2, set1_A3, set1_A4, 
                     set2_B1, set2_B2, set2_B3, set2_B4):
    """Fast simulation for two ciphertext sets."""
    if a1 == a2 or a1 == a3 or a2 == a3:
        return False
    
    # Initialize decks and buffers
    deck1 = init_identity_deck()
    deck2 = init_identity_deck()
    
    buf1 = np.zeros((N_SLOTS, N_WORDS), dtype=DTYPE)
    buf2 = np.zeros((N_SLOTS, N_WORDS), dtype=DTYPE)
    buf3 = np.zeros((N_SLOTS, N_WORDS), dtype=DTYPE)
    new_deck1 = np.zeros((N_SLOTS, N_WORDS), dtype=DTYPE)
    new_deck2 = np.zeros((N_SLOTS, N_WORDS), dtype=DTYPE)
    
    # Stage 1: Process A1 sequence
    for i in range(len(set1_A1)):
        if not advance_one(deck1, set1_A1[i], rot, a1, a2, a3, buf1, buf2, buf3, new_deck1):
            return False
        copy_deck(deck1, new_deck1)
        if not sweep_deck(deck1):
            return False
    
    # Stage 2: Process B1 sequence  
    for i in range(len(set2_B1)):
        if not advance_one(deck2, set2_B1[i], rot, a1, a2, a3, buf1, buf2, buf3, new_deck2):
            return False
        copy_deck(deck2, new_deck2)
        if not sweep_deck(deck2):
            return False
    
    # Stage 3: Process A2 = B2 (parallel constraints)
    for i in range(len(set1_A2)):
        if not parallel_step(deck1, deck2, set1_A2[i], set2_B2[i], rot, a1, a2, a3,
                           buf1, buf2, buf3, new_deck1, new_deck2):
            return False
    
    # Stage 4: Process A3 sequence
    for i in range(len(set1_A3)):
        if not advance_one(deck1, set1_A3[i], rot, a1, a2, a3, buf1, buf2, buf3, new_deck1):
            return False
        copy_deck(deck1, new_deck1)
        if not sweep_deck(deck1):
            return False
    
    # Stage 5: Process B3 sequence
    for i in range(len(set2_B3)):
        if not advance_one(deck2, set2_B3[i], rot, a1, a2, a3, buf1, buf2, buf3, new_deck2):
            return False
        copy_deck(deck2, new_deck2)
        if not sweep_deck(deck2):
            return False
    
    # Stage 6: Process A4 = B4 (parallel constraints)
    for i in range(len(set1_A4)):
        if not parallel_step(deck1, deck2, set1_A4[i], set2_B4[i], rot, a1, a2, a3,
                           buf1, buf2, buf3, new_deck1, new_deck2):
            return False
    
    return True

# === MAIN FUNCTION ===

def main():
    # Three sets of ciphertext data
    # Set 1
    c1_A1 = np.array([76], dtype=np.int32)
    c1_A2 = np.array([66, 5, 49, 75, 54], dtype=np.int32)
    c1_A3 = np.array([69, 46, 32, 1, 42, 60, 26, 48, 50, 80, 32, 24], dtype=np.int32)
    c1_A4 = np.array([55, 61, 47, 12, 21, 12, 49, 54, 34, 25, 36, 15, 56, 55], dtype=np.int32)

    # Set 2
    c2_B1 = np.array([63], dtype=np.int32)
    c2_B2 = np.array([66, 5, 49, 75, 54], dtype=np.int32)  # = A2
    c2_B3 = np.array([2, 60, 29, 40, 78, 47, 60, 75, 67, 71, 60, 2, 65, 7, 47, 14, 45, 74], dtype=np.int32)
    c2_B4 = np.array([59, 41, 80, 13, 60, 13, 81, 22, 35, 50, 40, 39, 2, 59], dtype=np.int32)
    
    # Set 3
    c3_C1 = np.array([34], dtype=np.int32)
    c3_C2 = np.array([66, 5, 49, 75, 54], dtype=np.int32)  # = A2
    c3_C3 = np.array([23, 74, 11, 13, 28, 26, 19, 48, 67, 57, 37, 60, 34, 28, 74, 10, 17], dtype=np.int32)
    c3_C4 = np.array([32, 11, 18, 19, 43, 19, 81, 42, 4, 62, 9, 46, 49, 32], dtype=np.int32)
    
    print("THREE-SET CIPHER SOLVER")
    print("="*80)
    
    print("Ciphertext data:")
    print("Set 1:")
    print(f"  A1 = {c1_A1.tolist()}")
    print(f"  A2 = {c1_A2.tolist()}")
    print(f"  A3 = {c1_A3.tolist()}")
    print(f"  A4 = {c1_A4.tolist()}")
    print("Set 2:")
    print(f"  B1 = {c2_B1.tolist()}")
    print(f"  B2 = {c2_B2.tolist()}")
    print(f"  B3 = {c2_B3.tolist()}")
    print(f"  B4 = {c2_B4.tolist()}")
    print("Set 3:")
    print(f"  C1 = {c3_C1.tolist()}")
    print(f"  C2 = {c3_C2.tolist()}")
    print(f"  C3 = {c3_C3.tolist()}")
    print(f"  C4 = {c3_C4.tolist()}")
    print()
    
    # Calculate search space
    anchor_combinations = 83 * 82 * 81 // 6  # C(83,3)
    total_combinations = 83 * anchor_combinations
    
    print(f"Search strategy:")
    print(f"1. Test parameters on Sets 1&2 (A2=B2 constraint)")
    print(f"2. For successful parameters, validate on Sets 1&3 (A2=C2 constraint)")
    print(f"3. Report only parameters that pass both tests")
    print()
    
    print(f"Search space:")
    print(f"ROT: 83 values (0-82)")
    print(f"Anchors: C(83,3) = {anchor_combinations:,} combinations")
    print(f"Total combinations: {total_combinations:,}")
    print()
    
    # Warm up JIT compiler
    print("Warming up JIT compiler...")
    simulate_two_sets(0, 0, 1, 2, c1_A1, c1_A2, c1_A3, c1_A4, c2_B1, c2_B2, c2_B3, c2_B4)
    print("JIT compilation complete.")
    print()
    
    # Track results
    stage1_successful = []  # Parameters that pass Sets 1&2
    final_successful = []   # Parameters that pass both tests
    total_tested = 0
    stage2_tested = 0
    
    # Start timing
    start_time = time.time()
    
    # Progress bar for stage 1
    pbar = tqdm(total=total_combinations, 
                desc="Stage 1: Sets 1&2",
                unit="tests",
                ncols=130,
                bar_format='{desc}: {percentage:3.0f}%|{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}, {rate_fmt}] Stage1: {postfix}')
    
    pbar.set_postfix_str("0")
    
    try:
        # Stage 1: Test Sets 1&2
        for rot in range(83):
            for a1, a2, a3 in combinations(range(83), 3):
                total_tested += 1
                
                # Test on Sets 1&2
                success = simulate_two_sets(rot, a1, a2, a3, c1_A1, c1_A2, c1_A3, c1_A4, 
                                          c2_B1, c2_B2, c2_B3, c2_B4)
                
                if success:
                    stage1_successful.append((rot, a1, a2, a3))
                    tqdm.write(f"🔍 Stage 1 SUCCESS: ROT={rot:2d}, A1={a1:2d}, A2={a2:2d}, A3={a3:2d}")
                    pbar.set_postfix_str(f"{len(stage1_successful)}")
                
                # Update progress
                if total_tested % 50000 == 0:
                    pbar.set_description(f"Stage 1: ROT={rot:2d}")
                
                pbar.update(1)
        
        pbar.close()
        
        # Stage 2: Test successful parameters on Sets 1&3
        if stage1_successful:
            print(f"\nStage 1 complete: {len(stage1_successful)} parameters passed")
            print("Starting Stage 2: Testing on Sets 1&3...")
            
            pbar2 = tqdm(total=len(stage1_successful),
                        desc="Stage 2: Sets 1&3",
                        unit="tests",
                        ncols=130)
            
            for rot, a1, a2, a3 in stage1_successful:
                stage2_tested += 1
                
                # Test on Sets 1&3
                success = simulate_two_sets(rot, a1, a2, a3, c1_A1, c1_A2, c1_A3, c1_A4, 
                                          c3_C1, c3_C2, c3_C3, c3_C4)
                
                if success:
                    final_successful.append((rot, a1, a2, a3))
                    tqdm.write(f"🎯 FINAL SUCCESS: ROT={rot:2d}, A1={a1:2d}, A2={a2:2d}, A3={a3:2d}")
                
                pbar2.update(1)
            
            pbar2.close()
        else:
            print("\nNo parameters passed Stage 1")
    
    except KeyboardInterrupt:
        tqdm.write("\n⚠️  Search interrupted by user")
        
    end_time = time.time()
    total_time = end_time - start_time
    
    print("\n" + "="*80)
    print("SEARCH RESULTS:")
    print("="*80)
    
    print(f"Stage 1 - Sets 1&2:")
    print(f"  Total combinations tested: {total_tested:,}")
    print(f"  Successful parameter sets: {len(stage1_successful)}")
    if total_tested > 0:
        print(f"  Success rate: {len(stage1_successful)/total_tested*100:.6f}%")
    
    print(f"\nStage 2 - Sets 1&3:")
    print(f"  Parameters tested: {stage2_tested}")
    print(f"  Final successful sets: {len(final_successful)}")
    if stage2_tested > 0:
        print(f"  Stage 2 success rate: {len(final_successful)/stage2_tested*100:.2f}%")
    
    print(f"\nOverall:")
    print(f"  Total execution time: {total_time:.1f}s")
    if total_tested > 0:
        print(f"  Average time per test: {total_time/total_tested*1000:.3f}ms")
        print(f"  Tests per second: {total_tested/total_time:.0f}")
    
    if final_successful:
        print(f"\n✅ FINAL SUCCESSFUL PARAMETER COMBINATIONS:")
        print("-" * 50)
        print(f"{'#':<3} {'ROT':<5} {'A1':<4} {'A2':<4} {'A3':<4}")
        print("-" * 50)
        
        for i, (rot, a1, a2, a3) in enumerate(final_successful, 1):
            print(f"{i:<3} {rot:<5} {a1:<4} {a2:<4} {a3:<4}")
        
        if len(final_successful) == 1:
            rot, a1, a2, a3 = final_successful[0]
            print(f"\n🎯 UNIQUE SOLUTION FOUND!")
            print(f"   ROT = {rot}")
            print(f"   ANCHOR1 = {a1}")
            print(f"   ANCHOR2 = {a2}")
            print(f"   ANCHOR3 = {a3}")
            print(f"\n   This solution works for all three ciphertext sets!")
        else:
            print(f"\n⚠️  MULTIPLE SOLUTIONS FOUND ({len(final_successful)} total)")
    else:
        if stage1_successful:
            print(f"\n❌ NO FINAL SOLUTIONS")
            print("   Parameters work for Sets 1&2 but not Sets 1&3")
            print("   This suggests inconsistency between the ciphertext sets")
        else:
            print(f"\n❌ NO SOLUTIONS FOUND")
            print("   No parameters work for Sets 1&2")
    
    # Performance statistics
    print(f"\nPERFORMANCE STATISTICS:")
    print("-" * 40)
    print(f"Engine: Numba JIT + uint64 bitsets")
    print(f"Memory per deck: {N_SLOTS * N_WORDS * 8} bytes")
    print(f"Two-stage filtering: {len(stage1_successful)} → {len(final_successful)}")

if __name__ == "__main__":
    main()