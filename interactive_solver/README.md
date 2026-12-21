# Noita Eyes — Interactive Guided-Guess Solver

A standalone, zero-build-step browser tool for exploring why changing the initial 83-card deck $D_0 \in S_{83}$ does **not** put you back at $83!$ brute force.

## Features
- **Live 83-Card $D_0$ Deck Grid**: watch the lazy partial bijection (`c ↔ q`) fill in across all 9 panels in real time as you type guesses.
- **Cross-Panel Forced-Character Cascade**: whenever a card of $D_0$ is pinned in one panel, any panel that touches that card immediately reveals the forced plaintext character (press `Tab` to accept forced chains).
- **Exact Conflict Highlighting**: immediately shows which earlier panel/position a conflicting guess collides with.
- **Dictionary-Constrained Guided Guesses (Offline)**: uses a compact 25k-word English trie (`wordlist.js`) to list only word completions that satisfy every bijection constraint (including ciphertext repeats inside the word).
- **Optional In-Browser LLM Reranker**: click **Load Browser LLM** to score valid word completions with `Xenova/gpt2` via Transformers.js (opt-in, no backend required).
- **Create & Share Mode**: enter your own messages, pick/randomize a $D_0$ seed, encrypt them, and copy a shareable challenge code or launch straight into Solve mode with $D_0$ hidden.

## Usage
Open `index.html` directly in any modern browser (or serve the folder with `python -m http.server`).
