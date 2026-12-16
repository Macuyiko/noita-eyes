import time
from typing import Dict, List, Tuple, Optional
from tqdm import tqdm
import copy

# === BDD ENGINE SELECTION ===

try:
    import dd.cudd as cudd_module
    BDD = cudd_module.BDD
except ImportError:
    print("ERROR: CUDD not available. Please install dd.cudd")
    exit(1)

def create_bdd_manager():
    """Create a CUDD BDD manager."""
    return BDD()

# === BDD HELPERS ===

def _and(bdd_manager, *nodes):
    """Variadic AND that short-cuts on FALSE / TRUE."""
    TRUE, FALSE = bdd_manager.true, bdd_manager.false
    res = TRUE
    for n in nodes:
        if n is TRUE:
            continue
        if n is FALSE:
            return FALSE
        res = n if res is TRUE else bdd_manager.apply('and', res, n)
    return res

def _or(bdd_manager, *nodes):
    """Variadic OR that short-cuts on FALSE / TRUE."""
    TRUE, FALSE = bdd_manager.true, bdd_manager.false
    res = FALSE
    for n in nodes:
        if n is FALSE:
            continue
        if n is TRUE:
            return TRUE
        res = n if res is FALSE else bdd_manager.apply('or', res, n)
    return res

def _not(bdd_manager, u):
    return bdd_manager.apply('not', u)

def _sat(bdd_manager, node) -> bool:
    return node is not bdd_manager.false

# === SOLVER CODE ===

N_SLOTS = 83

Deck = List[Dict[int, "bdd.Function"]]

class Impossible(Exception):
    """Raised when parameters contradict the observations."""

class Simulator:
    def __init__(self,
                 rot: int,
                 anchor1: int,
                 anchor2: int,
                 anchor3: int,
                 bdd_manager):
        self.ROT = rot
        self.A1 = anchor1
        self.A2 = anchor2
        self.A3 = anchor3
        self.bdd = bdd_manager
        
        # Declare variables for anchor choice encoding
        # For each slot s, we have C1[s] and C2[s] to encode three anchor choices:
        # anchor1: C1[s] && !C2[s]
        # anchor2: !C1[s] && C2[s]  
        # anchor3: !C1[s] && !C2[s]
        var_names = []
        for i in range(N_SLOTS):
            var_names.extend([f"C1_{i}", f"C2_{i}"])
        
        self.bdd.declare(*var_names)
        
        self.C1 = tuple(self.bdd.var(f"C1_{i}") for i in range(N_SLOTS))
        self.C2 = tuple(self.bdd.var(f"C2_{i}") for i in range(N_SLOTS))
        self.TRUE, self.FALSE = self.bdd.true, self.bdd.false

        # global rule (conjunction of all constraints)
        self.rules = self.TRUE

        # decks start as identity permutation
        template: Deck = [{i: self.TRUE} for i in range(N_SLOTS)]
        self.deck1: Deck = [slot.copy() for slot in template]
        self.deck2: Deck = [slot.copy() for slot in template]

    def _add(self, deck: Deck, idx: int, card: int, cond):
        """Merge (card,cond) into deck[idx] (OR if already present)."""
        # Quick satisfiability check using BDD conjunction
        combined = _and(self.bdd, self.rules, cond)
        if not _sat(self.bdd, combined):
            return
            
        slot = deck[idx]
        if card in slot:
            # Use BDD OR operation for merging conditions
            slot[card] = _or(self.bdd, slot[card], cond)
        else:
            slot[card] = cond

    def _sweep_deck(self, deck: Deck) -> None:
        """Remove impossible card/slot pairs."""
        # Check for empty slots
        for s in range(N_SLOTS):
            for card in list(deck[s].keys()):
                cond = deck[s][card]
                combined = _and(self.bdd, self.rules, cond)
                if not _sat(self.bdd, combined):
                    del deck[s][card]
            
            if not deck[s]:
                raise Impossible(f"slot {s} became empty")

        # Verify all cards are still present somewhere
        present = {c for slot in deck for c in slot}
        if len(present) < N_SLOTS:
            raise Impossible("a card vanished completely")

    def _advance_one(self, deck: Deck, card: int) -> Deck:
        """Process one plaintext letter with three anchor choices."""
        # Create deep copy of current deck state
        old = deck
        new = [dict() for x in old]

        # Find all slots where the card currently exists
        for s in range(N_SLOTS):
            if card in deck[s]:
                
                # --- Anchor-1 branch (when C1[s] && !C2[s]) ---
                to_swap = [slot.copy() for slot in old]
                # Isolate card to slot s
                for pos in range(N_SLOTS):
                    if pos != s:
                        to_swap[pos].pop(card, None)
                to_swap[s] = {card: to_swap[s][card]}
                # Swap with anchor1
                to_swap[self.A1], to_swap[s] = to_swap[s], to_swap[self.A1]
                
                # Add with anchor1 condition: C1[s] && !C2[s]
                anchor1_cond = _and(self.bdd, self.C1[s], _not(self.bdd, self.C2[s]))
                for pos in range(len(to_swap)):
                    for u_card, u_cond in to_swap[pos].items():
                        combined_cond = _and(self.bdd, u_cond, deck[s][card], anchor1_cond)
                        self._add(new, pos, u_card, combined_cond)

                # --- Anchor-2 branch (when !C1[s] && C2[s]) ---
                to_swap = [slot.copy() for slot in old]
                # Isolate card to slot s
                for pos in range(N_SLOTS):
                    if pos != s:
                        to_swap[pos].pop(card, None)
                to_swap[s] = {card: to_swap[s][card]}
                # Swap with anchor2
                to_swap[self.A2], to_swap[s] = to_swap[s], to_swap[self.A2]
                
                # Add with anchor2 condition: !C1[s] && C2[s]
                anchor2_cond = _and(self.bdd, _not(self.bdd, self.C1[s]), self.C2[s])
                for pos in range(len(to_swap)):
                    for u_card, u_cond in to_swap[pos].items():
                        combined_cond = _and(self.bdd, u_cond, deck[s][card], anchor2_cond)
                        self._add(new, pos, u_card, combined_cond)

                # --- Anchor-3 branch (when !C1[s] && !C2[s]) ---
                to_swap = [slot.copy() for slot in old]
                # Isolate card to slot s
                for pos in range(N_SLOTS):
                    if pos != s:
                        to_swap[pos].pop(card, None)
                to_swap[s] = {card: to_swap[s][card]}
                # Swap with anchor3
                to_swap[self.A3], to_swap[s] = to_swap[s], to_swap[self.A3]
                
                # Add with anchor3 condition: !C1[s] && !C2[s]
                anchor3_cond = _and(self.bdd, _not(self.bdd, self.C1[s]), _not(self.bdd, self.C2[s]))
                for pos in range(len(to_swap)):
                    for u_card, u_cond in to_swap[pos].items():
                        combined_cond = _and(self.bdd, u_cond, deck[s][card], anchor3_cond)
                        self._add(new, pos, u_card, combined_cond)

        # Apply left rotation by ROT positions
        rotated = new[self.ROT:] + new[:self.ROT]
        return rotated

    def _parallel_step(self, card1: int, card2: int) -> None:
        """Handle an equality observation (card1 == card2 slot)."""
        # Build disjunction: card1 and card2 are in the same slot
        slot_constraints = []
        
        for i in range(N_SLOTS):
            c1_cond = self.deck1[i].get(card1)
            c2_cond = self.deck2[i].get(card2)
            
            if c1_cond is not None and c2_cond is not None:
                same_slot_constraint = _and(self.bdd, c1_cond, c2_cond)
                slot_constraints.append(same_slot_constraint)
        
        if not slot_constraints:
            raise Impossible("cards never occupy same slot")
            
        # Create disjunction of all possible same-slot scenarios
        disj = _or(self.bdd, *slot_constraints)
        
        if disj is self.FALSE:
            raise Impossible("cards never occupy same slot")

        # Add constraint to global rules
        self.rules = _and(self.bdd, self.rules, disj)
        if self.rules is self.FALSE:
            raise Impossible("inconsistent rules")

        # Sweep decks
        self._sweep_deck(self.deck1)
        self._sweep_deck(self.deck2)

        # Advance both decks with their respective cards
        self.deck1 = self._advance_one(self.deck1, card1)
        self.deck2 = self._advance_one(self.deck2, card2)

    def run(self, c1_A1, c1_A2, c1_A3, c1_A4, c2_B1, c2_B2, c2_B3, c2_B4) -> None:
        """Execute the complete simulation with the provided ciphertext data."""
        try:
            # Process A1 / B1 sequences independently
            for k in c1_A1:
                self.deck1 = self._advance_one(self.deck1, k)
            for k in c2_B1:
                self.deck2 = self._advance_one(self.deck2, k)

            # Process A2 = B2 (parallel constraint)
            for ca, cb in zip(c1_A2, c2_B2):
                self._parallel_step(ca, cb)

            # Process A3 / B3 sequences independently
            for k in c1_A3:
                self.deck1 = self._advance_one(self.deck1, k)
            for k in c2_B3:
                self.deck2 = self._advance_one(self.deck2, k)

            # Process A4 = B4 (parallel constraint)
            for ca, cb in zip(c1_A4, c2_B4):
                self._parallel_step(ca, cb)
                
        except Impossible as e:
            raise Impossible(f"Simulation failed: {e}")

def simulate_two_sets(rot: int, a1: int, a2: int, a3: int, 
                     set1_A1, set1_A2, set1_A3, set1_A4, 
                     set2_B1, set2_B2, set2_B3, set2_B4) -> bool:
    """Run simulation with given parameters and return success status."""
    if a1 == a2 or a1 == a3 or a2 == a3:
        return False
        
    try:
        bdd_manager = create_bdd_manager()
        sim = Simulator(rot, a1, a2, a3, bdd_manager)
        sim.run(set1_A1, set1_A2, set1_A3, set1_A4, set2_B1, set2_B2, set2_B3, set2_B4)
        return True
    except Impossible:
        return False

# === MAIN FUNCTION ===

def main():
    # Three sets of ciphertext data
    # Set 1
    c1_A1 = [76]
    c1_A2 = [66, 5, 49, 75, 54]
    c1_A3 = [69, 46, 32, 1, 42, 60, 26, 48, 50, 80, 32, 24]
    c1_A4 = [55, 61, 47, 12, 21, 12, 49, 54, 34, 25, 36, 15, 56, 55]

    # Set 2
    c2_B1 = [63]
    c2_B2 = [66, 5, 49, 75, 54]  # = A2
    c2_B3 = [2, 60, 29, 40, 78, 47, 60, 75, 67, 71, 60, 2, 65, 7, 47, 14, 45, 74]
    c2_B4 = [59, 41, 80, 13, 60, 13, 81, 22, 35, 50, 40, 39, 2, 59]
    
    # Set 3
    c3_C1 = [34]
    c3_C2 = [66, 5, 49, 75, 54]  # = A2
    c3_C3 = [23, 74, 11, 13, 28, 26, 19, 48, 67, 57, 37, 60, 34, 28, 74, 10, 17]
    c3_C4 = [32, 11, 18, 19, 43, 19, 81, 42, 4, 62, 9, 46, 49, 32]
    
    # Specific successful configurations to test
    successful_configs = [
        (7, 18, 34, 52),
        (7, 24, 39, 48),
        (7, 38, 39, 41),
        (7, 38, 39, 48),
        (7, 38, 40, 41),
        (7, 38, 48, 60),
        (7, 39, 48, 52),
        (7, 41, 52, 53),
        (7, 41, 52, 60),
        (14, 14, 73, 80),
        (21, 24, 59, 73),
        (23, 26, 52, 60),
        (43, 0, 4, 72),
    ]
    
    print("THREE-SET BDD CIPHER SOLVER")
    print("="*80)
    
    print("Ciphertext data:")
    print("Set 1:")
    print(f"  A1 = {c1_A1}")
    print(f"  A2 = {c1_A2}")
    print(f"  A3 = {c1_A3}")
    print(f"  A4 = {c1_A4}")
    print("Set 2:")
    print(f"  B1 = {c2_B1}")
    print(f"  B2 = {c2_B2}")
    print(f"  B3 = {c2_B3}")
    print(f"  B4 = {c2_B4}")
    print("Set 3:")
    print(f"  C1 = {c3_C1}")
    print(f"  C2 = {c3_C2}")
    print(f"  C3 = {c3_C3}")
    print(f"  C4 = {c3_C4}")
    print()
    
    print(f"Testing {len(successful_configs)} specific parameter configurations:")
    print("Strategy:")
    print("1. Test parameters on Sets 1&2 (A2=B2 constraint)")
    print("2. For successful parameters, validate on Sets 1&3 (A2=C2 constraint)")
    print("3. Report only parameters that pass both tests")
    print()
    
    # Track results
    stage1_successful = []  # Parameters that pass Sets 1&2
    final_successful = []   # Parameters that pass both tests
    
    # Start timing
    start_time = time.time()
    
    # Progress bar for stage 1
    pbar = tqdm(total=len(successful_configs), 
                desc="Stage 1: Sets 1&2",
                unit="tests",
                ncols=130)
    
    try:
        # Stage 1: Test Sets 1&2
        print("Stage 1: Testing on Sets 1&2...")
        for i, (rot, a1, a2, a3) in enumerate(successful_configs):
            print(f"Testing config {i+1}: ROT={rot}, A1={a1}, A2={a2}, A3={a3}")
            
            success = simulate_two_sets(rot, a1, a2, a3, c1_A1, c1_A2, c1_A3, c1_A4, 
                                      c2_B1, c2_B2, c2_B3, c2_B4)
            
            if success:
                stage1_successful.append((rot, a1, a2, a3))
                print(f"  ✅ Stage 1 SUCCESS")
            else:
                print(f"  ❌ Stage 1 FAILED")
            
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
                print(f"Testing config: ROT={rot}, A1={a1}, A2={a2}, A3={a3}")
                
                success = simulate_two_sets(rot, a1, a2, a3, c1_A1, c1_A2, c1_A3, c1_A4, 
                                          c3_C1, c3_C2, c3_C3, c3_C4)
                
                if success:
                    final_successful.append((rot, a1, a2, a3))
                    print(f"  ✅ Stage 2 SUCCESS - FINAL SOLUTION!")
                else:
                    print(f"  ❌ Stage 2 FAILED")
                
                pbar2.update(1)
            
            pbar2.close()
        else:
            print("\nNo parameters passed Stage 1")
    
    except KeyboardInterrupt:
        print("\n⚠️  Search interrupted by user")
        
    end_time = time.time()
    total_time = end_time - start_time
    
    print("\n" + "="*80)
    print("SEARCH RESULTS:")
    print("="*80)
    
    print(f"Tested configurations: {len(successful_configs)}")
    print(f"Stage 1 successful (Sets 1&2): {len(stage1_successful)}")
    print(f"Stage 2 successful (Sets 1&3): {len(final_successful)}")
    print(f"Total execution time: {total_time:.1f}s")
    print(f"Average time per config: {total_time/len(successful_configs):.2f}s")
    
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
    print(f"Engine: CUDD BDD with three-anchor encoding")
    print(f"Variables per simulation: {2 * N_SLOTS} (C1[0..82], C2[0..82])")
    print(f"Anchor encoding: A1=C1[s]∧¬C2[s], A2=¬C1[s]∧C2[s], A3=¬C1[s]∧¬C2[s]")

if __name__ == "__main__":
    main()