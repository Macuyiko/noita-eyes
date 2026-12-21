/* Noita Eyes — Interactive D0 Guided-Guess Workbench
 * Exact right-action cipher model (identical to amon_replay.py / zero_crib_d0_clean.py).
 */
(() => {
  'use strict';

  // -------------------------------------------------------------------------
  // 1. Exact Cipher Tables (83-card deck, right-action update)
  // -------------------------------------------------------------------------
  const ALPH = new Array(83).fill(null);
  const INV_ALPH = Object.create(null);

  for (let i = 0; i < 26; i++) {
    const ch = String.fromCharCode(122 - i); // 'z'..'a'
    ALPH[i] = ch;
    INV_ALPH[ch] = i;
  }
  ALPH[26] = '.'; INV_ALPH['.'] = 26;
  ALPH[27] = ','; INV_ALPH[','] = 27;
  ALPH[28] = ' '; INV_ALPH[' '] = 28;
  ALPH[33] = '?'; INV_ALPH['?'] = 33;
  for (let i = 0; i < 26; i++) {
    const ch = String.fromCharCode(65 + i); // 'A'..'Z'
    ALPH[47 + i] = ch;
    INV_ALPH[ch] = 47 + i;
  }
  for (let i = 0; i < 10; i++) {
    const ch = String.fromCharCode(48 + i); // '0'..'9'
    ALPH[73 + i] = ch;
    INV_ALPH[ch] = 73 + i;
  }

  // Precompute perm[p][new_idx] = old_idx for all p in 0..82
  const PERM = Array.from({ length: 83 }, (_, p) => {
    const row = new Uint8Array(83);
    for (let x = 0; x < 83; x++) {
      const y = x === 82 ? p : x + (x >= p ? 1 : 0);
      row[(2 * y + 1) % 83] = x;
    }
    return row;
  });

  function stepDeck(deck, p) {
    const pm = PERM[p];
    const next = new Uint8Array(83);
    for (let i = 0; i < 83; i++) next[i] = deck[pm[i]];
    return next;
  }

  function encryptText(text, d0) {
    const d = Uint8Array.from(d0);
    const out = new Array(text.length);
    for (let t = 0; t < text.length; t++) {
      const p = INV_ALPH[text[t]];
      if (p === undefined) throw new Error(`Unsupported character: ${JSON.stringify(text[t])}`);
      out[t] = d[p];
      const pm = PERM[p];
      const nd = new Uint8Array(83);
      for (let i = 0; i < 83; i++) nd[i] = d[pm[i]];
      d.set(nd);
    }
    return out;
  }

  // Deterministic PRNG (Mulberry32) for reproducible random D0 from any seed string
  function hashSeed(str) {
    let h = 2166136261 >>> 0;
    for (let i = 0; i < str.length; i++) {
      h ^= str.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    return h >>> 0;
  }

  function randomDeck(seedStr) {
    let a = hashSeed(String(seedStr));
    const rand = () => {
      a = (a + 0x6D2B79F5) >>> 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
    const arr = Array.from({ length: 83 }, (_, i) => i);
    for (let i = 82; i > 0; i--) {
      const j = Math.floor(rand() * (i + 1));
      [arr[i], arr[j]] = [arr[j], arr[i]];
    }
    return arr;
  }

  // -------------------------------------------------------------------------
  // 2. Presets
  // -------------------------------------------------------------------------
  const PRESETS = {
    noita: {
      E1: '1. What is more valuable gold or the knowledge to make gold? The knowledge to make gold, of course.',
      W1: '2. What is more valuable life or the knowledge to create life? The knowledge to create life, of course.',
      E2: '3. What is more valuable happiness or the knowledge to create happiness? The knowledge to create happiness, of course.',
      W2: '4. If gold has no value, why do seek it? We seek it, so our God can use the riches to gain knowledge. ',
      E3: '5. If our lives have no value, why do we live? We live to serve our God, so that our God may gain knowledge through our lives and deaths.',
      W3: '6. If happiness has no value, why do we exist? We exist to serve our God, may our God use our empty lives to gain knowledge.',
      E4: '7. If our God has no eyes, how can our God see? We must give our eyes to our God, so that our God can see what is true.',
      W4: '8. If our God has no hands, how can our God feel? We must give our hands to our God, so that our God can feel the truth.',
      E5: '9. If our God has no ears, how can our God hear? We must give our ears to our God, so that our God hear the truth.',
    },
    unseen: {
      M1: 'When the winter wind blows across the frozen valley, the old lantern still glows above the stone bridge.',
      M2: 'Every morning the baker opens the wooden shutters and listens to the quiet footsteps in the narrow street.',
      M3: 'Several ships left the harbor before dawn, carrying timber, copper, and letters toward the southern islands.',
      M4: 'Nobody knew why the brass clock stopped at midnight, yet its hands moved again when the rain finally ceased.',
      M5: 'During the long summer drought, travelers followed the dry riverbed until they reached a clear mountain spring.',
      M6: 'Although the library map was faded and torn, the scholar traced the hidden tunnel beneath the eastern tower.',
      M7: 'Across the open meadow, three silver birds circled the ancient oak tree before vanishing into the mist.',
      M8: 'Before the storm arrived, the captain checked every rope, locked the cargo hatch, and studied the compass.',
      M9: 'After many years of silence, the distant bell rang twice and reminded the village of an older promise.',
    },
    recipe: {
      M1: '1. Preheat the oven to two hundred degrees celsius, making sure not to burn yourself.',
      M2: '2. Halve one kilogram of ripe tomatoes, making sure not to cut yourself.',
      M3: '3. Chop two onions and peel six garlic cloves, making sure not to cry.',
      M4: '4. Toss everything with olive oil, salt and pepper, making sure not to add too much.',
      M5: '5. Roast for thirty five minutes until caramelised.',
      M6: '6. Transfer to a pot with five hundred milliliters of vegetable stock, making sure the liquid covers the ingredients.',
      M7: '7. Simmer for ten minutes with fresh basil, making sure the flavors meld.',
      M8: '8. Blend until silky smooth and stir in one hundred milliliters of cream, making sure to have a tasty result.',
      M9: '9. When the soup is ready, serve it hot in warm bowls with fresh basil, parmesan and crusty sourdough bread so your god can enjoy the meal.',
    },
    dessert: {
      M1: '1. Preheat the oven to one hundred and eighty degrees celsius, making sure not to burn yourself.',
      M2: '2. Chop two hundred grams of dark chocolate, making sure not to cut yourself.',
      M3: '3. Melt the chocolate with one hundred grams of butter, making sure not to burn the mixture.',
      M4: '4. Whisk three eggs with one hundred grams of sugar, making sure the mixture becomes light and fluffy.',
      M5: '5. Gently fold the melted chocolate into the egg mixture.',
      M6: '6. Add seventy five grams of flour and a pinch of salt, making sure no lumps remain.',
      M7: '7. Pour the batter into a greased baking tin, making sure it spreads evenly.',
      M8: '8. Bake for twenty minutes until slightly firm, making sure the center remains soft and gooey.',
      M9: '9. When the chocolate cake is ready, serve it warm with vanilla ice cream, fresh strawberries and powdered sugar so your god can enjoy the dessert.',
    },
  };

  // -------------------------------------------------------------------------
  // 3. Dictionary Wordlist (sorted by frequency from wordlist.js)
  // -------------------------------------------------------------------------
  const WORDS = (window.WORDLIST || '').split(' ').filter(Boolean);
  const WORD_RANK = new Map();
  WORDS.forEach((w, i) => WORD_RANK.set(w, i));

  // Index words by first letter AND build compact JS trie for browser beam search
  const BY_FIRST_LETTER = Object.create(null);
  const TRIE_ROOT = { ch: Object.create(null), wordScore: -1e9, maxScore: -1e9 };
  for (let i = 0; i < WORDS.length; i++) {
    const w = WORDS[i];
    const first = w[0];
    if (!BY_FIRST_LETTER[first]) BY_FIRST_LETTER[first] = [];
    BY_FIRST_LETTER[first].push(w);
    // Approximate Zipf-like log-prob from rank: -0.65 * ln(i + 2)
    const wScore = -0.65 * Math.log(i + 2);
    let node = TRIE_ROOT;
    if (wScore > node.maxScore) node.maxScore = wScore;
    for (let k = 0; k < w.length; k++) {
      const c = w[k];
      let next = node.ch[c];
      if (!next) {
        next = { ch: Object.create(null), wordScore: -1e9, maxScore: wScore };
        node.ch[c] = next;
      } else if (wScore > next.maxScore) {
        next.maxScore = wScore;
      }
      node = next;
    }
    if (wScore > node.wordScore) node.wordScore = wScore;
  }

  // Fast browser word-trie beam search on a single panel from offset `startT` to `endT`
  // Modes: 0=sentence-start (Upper or digit at t=0), 1=in-word (lower or punct/space),
  //        2=after-space (lower or mid-Upper), 3=after-lead-digit ('.'), 4=after-comma (' '), 5=after-punct (' ')
  function jsBeamSearch(ct, startT, endT, dk0, c2q0, q2c0, initMode, initNode, beamWidth = 450, allowMidUpper = true) {
    let beam = [{
      dk: dk0,
      c2: new Int8Array(c2q0),
      q2: new Int8Array(q2c0),
      mode: initMode,
      node: initNode,
      score: 0,
      text: '',
    }];

    for (let t = startT; t < endT; t++) {
      const c = ct[t];
      const nextBeam = [];

      for (let bi = 0; bi < beam.length; bi++) {
        const st = beam[bi];
        const pinnedQ = st.c2[c];

        const tryChar = (ch, nNode, nMode, delta) => {
          const p = INV_ALPH[ch];
          const q = st.dk[p];
          if (pinnedQ !== -1) {
            if (q !== pinnedQ) return;
          } else {
            if (st.q2[q] !== -1) return;
          }
          const nc2 = new Int8Array(st.c2);
          const nq2 = new Int8Array(st.q2);
          nc2[c] = q;
          nq2[q] = c;
          nextBeam.push({
            dk: stepDeck(st.dk, p),
            c2: nc2,
            q2: nq2,
            mode: nMode,
            node: nNode,
            score: st.score + delta,
            text: st.text + ch,
          });
        };

        if (pinnedQ !== -1) {
          // Forced slot lookup!
          let p = -1;
          for (let s = 0; s < 83; s++) if (st.dk[s] === pinnedQ) { p = s; break; }
          if (p === -1 || ALPH[p] === null) continue;
          const ch = ALPH[p];
          if (st.mode === 0) {
            if (ch >= 'A' && ch <= 'Z') {
              const v = TRIE_ROOT.ch[ch.toLowerCase()];
              if (v) tryChar(ch, v, 1, v.maxScore - TRIE_ROOT.maxScore);
            } else if (t === 0 && ch >= '0' && ch <= '9') {
              tryChar(ch, TRIE_ROOT, 3, -0.2);
            }
          } else if (st.mode === 1) {
            if (ch >= 'a' && ch <= 'z') {
              const v = st.node.ch[ch];
              if (v) tryChar(ch, v, 1, v.maxScore - st.node.maxScore);
            } else if (st.node.wordScore > -1e8 && (ch === ' ' || ch === ',' || ch === '.' || ch === '?')) {
              const finDelta = st.node.wordScore - st.node.maxScore + (ch === ' ' ? -0.1 : ch === ',' ? -1.4 : -1.8);
              tryChar(ch, TRIE_ROOT, ch === ' ' ? 2 : ch === ',' ? 4 : 5, finDelta);
            }
          } else if (st.mode === 2) {
            if (ch >= 'a' && ch <= 'z') {
              const v = TRIE_ROOT.ch[ch];
              if (v) tryChar(ch, v, 1, v.maxScore);
            } else if (allowMidUpper && ch >= 'A' && ch <= 'Z') {
              const v = TRIE_ROOT.ch[ch.toLowerCase()];
              if (v) tryChar(ch, v, 1, v.maxScore - 2.2);
            }
          } else if (st.mode === 3 && ch === '.') {
            tryChar('.', TRIE_ROOT, 5, -0.1);
          } else if ((st.mode === 4 || st.mode === 5) && ch === ' ') {
            tryChar(' ', TRIE_ROOT, st.mode === 4 ? 2 : 0, -0.05);
          }
        } else {
          // Unseen CT symbol: branch over valid trie transitions
          if (st.mode === 0) {
            for (const lc in TRIE_ROOT.ch) {
              const v = TRIE_ROOT.ch[lc];
              tryChar(lc.toUpperCase(), v, 1, v.maxScore - TRIE_ROOT.maxScore);
            }
            if (t === 0) {
              for (const dch of '123456789') tryChar(dch, TRIE_ROOT, 3, -0.2);
            }
          } else if (st.mode === 1) {
            for (const lc in st.node.ch) {
              const v = st.node.ch[lc];
              tryChar(lc, v, 1, v.maxScore - st.node.maxScore);
            }
            if (st.node.wordScore > -1e8) {
              const base = st.node.wordScore - st.node.maxScore;
              tryChar(' ', TRIE_ROOT, 2, base - 0.1);
              tryChar(',', TRIE_ROOT, 4, base - 1.4);
              tryChar('.', TRIE_ROOT, 5, base - 1.8);
              tryChar('?', TRIE_ROOT, 5, base - 2.2);
            }
          } else if (st.mode === 2) {
            for (const lc in TRIE_ROOT.ch) {
              const v = TRIE_ROOT.ch[lc];
              tryChar(lc, v, 1, v.maxScore);
              if (allowMidUpper) tryChar(lc.toUpperCase(), v, 1, v.maxScore - 2.2);
            }
          } else if (st.mode === 3) {
            tryChar('.', TRIE_ROOT, 5, -0.1);
          } else if (st.mode === 4 || st.mode === 5) {
            tryChar(' ', TRIE_ROOT, st.mode === 4 ? 2 : 0, -0.05);
          }
        }
      }

      if (!nextBeam.length) return [];
      if (nextBeam.length > beamWidth) {
        nextBeam.sort((a, b) => b.score - a.score);
        nextBeam.length = beamWidth;
      }
      beam = nextBeam;
    }

    // Rank final states (reward completed words / sentence end if endT === ct.length)
    for (const st of beam) {
      if (endT === ct.length) {
        if (st.mode === 5 || st.mode === 0) st.score += 2.0;
        else if (st.mode === 1 && st.node.wordScore < -1e8) st.score -= 10.0;
      }
    }
    beam.sort((a, b) => b.score - a.score);
    return beam;
  }

  function inferCursorModeNode(typedStr) {
    if (!typedStr.length) return { mode: 0, node: TRIE_ROOT };
    const last = typedStr[typedStr.length - 1];
    if (last === ' ') {
      if (typedStr.length >= 2 && (typedStr[typedStr.length - 2] === '.' || typedStr[typedStr.length - 2] === '?')) {
        return { mode: 0, node: TRIE_ROOT };
      }
      return { mode: 2, node: TRIE_ROOT };
    }
    if (last === ',') return { mode: 4, node: TRIE_ROOT };
    if (last === '.' || last === '?') return { mode: 5, node: TRIE_ROOT };
    if (typedStr.length === 1 && last >= '0' && last <= '9') return { mode: 3, node: TRIE_ROOT };
    const m = typedStr.match(/([A-Za-z]+)$/);
    if (m) {
      let node = TRIE_ROOT;
      for (const ch of m[1].toLowerCase()) {
        if (!node.ch[ch]) return { mode: 2, node: TRIE_ROOT };
        node = node.ch[ch];
      }
      return { mode: 1, node };
    }
    return { mode: 2, node: TRIE_ROOT };
  }

  // -------------------------------------------------------------------------
  // 4. Application State
  // -------------------------------------------------------------------------
  let state = {
    panels: [],        // [{ id, ct: number[], reps: Set<number> }]
    guesses: {},       // { [panelId]: string } (prefix typed so far)
    activeId: null,
    truePt: null,      // optional hidden ground truth for "Check Progress"
    trueD0: null,
    undoStack: [],
    checkpoints: [],   // [{ name, guesses, pinnedCount }]
    showCt: true,
    llm: null,         // optional Transformers.js { tokenizer, model }
    llmLoading: false,
  };

  // -------------------------------------------------------------------------
  // 5. Global Bijection Solver & Conflict Attribution
  // -------------------------------------------------------------------------
  function computeGlobalState() {
    const c2q = new Int8Array(83).fill(-1);
    const q2c = new Int8Array(83).fill(-1);
    const cSource = new Array(83).fill(null); // "M1:12"
    const qSource = new Array(83).fill(null);
    const panelDecks = {};     // deck right AFTER typed prefix
    const conflicts = {};      // { [panelId]: Map<pos, reasonString> }

    // Pass 1: step through every typed character across all panels
    for (const p of state.panels) {
      const g = state.guesses[p.id] || '';
      let dk = Uint8Array.from({ length: 83 }, (_, i) => i);
      const pConf = new Map();
      for (let t = 0; t < g.length && t < p.ct.length; t++) {
        const ch = g[t];
        const slot = INV_ALPH[ch];
        if (slot === undefined) {
          pConf.set(t, `Invalid char '${ch}'`);
          continue;
        }
        const c = p.ct[t];
        const q = dk[slot];
        let bad = false;
        if (c2q[c] !== -1 && c2q[c] !== q) {
          pConf.set(t, `CT ${c} already bound to q=${c2q[c]} (at ${cSource[c]}), not q=${q}`);
          bad = true;
        }
        if (q2c[q] !== -1 && q2c[q] !== c) {
          pConf.set(t, `Card q=${q} already bound to CT ${q2c[q]} (at ${qSource[q]}), not CT ${c}`);
          bad = true;
        }
        if (!bad) {
          if (c2q[c] === -1) {
            c2q[c] = q;
            cSource[c] = `${p.id}:${t}`;
          }
          if (q2c[q] === -1) {
            q2c[q] = c;
            qSource[q] = `${p.id}:${t}`;
          }
        }
        dk = stepDeck(dk, slot);
      }
      panelDecks[p.id] = dk;
      conflicts[p.id] = pConf;
    }

    // Auto-complete the 83rd card if 82 are pinned!
    let pinnedCount = 0;
    let autoLastQ = -1;
    let missC = -1, missQ = -1;
    for (let i = 0; i < 83; i++) {
      if (c2q[i] !== -1) pinnedCount++;
      else missC = i;
      if (q2c[i] === -1) missQ = i;
    }
    if (pinnedCount === 82 && missC !== -1 && missQ !== -1) {
      c2q[missC] = missQ;
      q2c[missQ] = missC;
      cSource[missC] = 'auto (83rd card)';
      qSource[missQ] = 'auto (83rd card)';
      autoLastQ = missQ;
      pinnedCount = 83;
    }

    // Pass 2: compute forced continuation preview for each panel right after its cursor
    const forcedChains = {}; // { [panelId]: string }
    for (const p of state.panels) {
      const g = state.guesses[p.id] || '';
      let dk = panelDecks[p.id];
      let chain = '';
      for (let t = g.length; t < p.ct.length; t++) {
        const c = p.ct[t];
        const q = c2q[c];
        if (q === -1) break;
        // Find slot p_slot where dk[p_slot] === q
        let slot = -1;
        for (let s = 0; s < 83; s++) {
          if (dk[s] === q) { slot = s; break; }
        }
        if (slot === -1 || ALPH[slot] === null) break;
        chain += ALPH[slot];
        dk = stepDeck(dk, slot);
      }
      forcedChains[p.id] = chain;
    }

    return { c2q, q2c, cSource, qSource, panelDecks, conflicts, forcedChains, pinnedCount, autoLastQ };
  }

  // Zero-allocation scratch buffers for checkExtension
  const _extC2 = new Int8Array(83);
  const _extQ2 = new Int8Array(83);
  const _extDkA = new Uint8Array(83);
  const _extDkB = new Uint8Array(83);

  // Check if appending `str` at cursor of panel `p` is 100% consistent with (c2q, q2c)
  function checkExtension(p, startIdx, dk0, c2q0, q2c0, str) {
    if (startIdx + str.length > p.ct.length) return null;
    _extC2.set(c2q0);
    _extQ2.set(q2c0);
    _extDkA.set(dk0);
    let curDk = _extDkA;
    let nxtDk = _extDkB;
    let newlyPinned = 0;
    let forcedHits = 0;
    for (let i = 0; i < str.length; i++) {
      const slot = INV_ALPH[str[i]];
      if (slot === undefined) return null;
      const c = p.ct[startIdx + i];
      const q = curDk[slot];
      if (_extC2[c] !== -1) {
        if (_extC2[c] !== q) return null;
        forcedHits++;
      } else {
        if (_extQ2[q] !== -1 && _extQ2[q] !== c) return null;
        _extC2[c] = q;
        _extQ2[q] = c;
        newlyPinned++;
      }
      const pm = PERM[slot];
      for (let k = 0; k < 83; k++) nxtDk[k] = curDk[pm[k]];
      const tmp = curDk;
      curDk = nxtDk;
      nxtDk = tmp;
    }
    return { newlyPinned, forcedHits };
  }

  // -------------------------------------------------------------------------
  // 6. Guided Guess: Valid Next Characters & Word Completions
  // -------------------------------------------------------------------------
  function computeGuidedSuggestions(gs) {
    const p = state.panels.find(x => x.id === state.activeId);
    if (!p) return { chars: [], words: [], partial: '', isStartOfWord: true, t: 0 };
    const g = state.guesses[p.id] || '';
    const t = g.length;
    if (t >= p.ct.length) return { chars: [], words: [], partial: '', isStartOfWord: true, t };

    const dk = gs.panelDecks[p.id];
    const c = p.ct[t];
    const forcedQ = gs.c2q[c];

    // Valid next characters in ALPH
    const validChars = [];
    for (let slot = 0; slot < 83; slot++) {
      const ch = ALPH[slot];
      if (ch === null) continue;
      const q = dk[slot];
      if (forcedQ !== -1) {
        if (q === forcedQ) validChars.push({ ch, forced: true });
      } else {
        if (gs.q2c[q] === -1) validChars.push({ ch, forced: false });
      }
    }

    // Parse current partial word from end of `g`
    const m = g.match(/([A-Za-z]+)$/);
    const partial = m ? m[1] : '';
    const isStartOfWord = partial.length === 0;
    const afterPunct = /[.,?]$/.test(g);
    const afterLeadDigit = t === 1 && /^[0-9]$/.test(g);
    const isSentenceStart =
      t === 0 ||
      /(?:[.?!]\s)$/.test(g) ||
      /[.?]$/.test(g);

    // Build candidate word completions consistent with EVERY bijection constraint through the word!
    const validWords = [];
    if (afterLeadDigit) {
      const ok = checkExtension(p, t, dk, gs.c2q, gs.q2c, '. ');
      if (ok) {
        validWords.push({ display: '. ', insert: '. ', rank: -20, forcedHits: ok.forcedHits, newlyPinned: ok.newlyPinned });
      }
    } else if (!isStartOfWord) {
      const lowPart = partial.toLowerCase();
      const bucket = BY_FIRST_LETTER[lowPart[0]] || [];
      for (let i = 0; i < bucket.length && validWords.length < 40; i++) {
        const w = bucket[i];
        if (!w.startsWith(lowPart)) continue;
        const rem = w.slice(lowPart.length);
        // Require either end-of-panel or valid word terminator (' ', ',', '.', '?')
        const endsAtL = t + rem.length === p.ct.length;
        const terms = endsAtL ? [''] : [' ', ',', '.', '?'];
        for (const term of terms) {
          const ext = rem + term;
          const ok = checkExtension(p, t, dk, gs.c2q, gs.q2c, ext);
          if (ok) {
            validWords.push({
              display: partial + ext,
              insert: ext,
              rank: i,
              forcedHits: ok.forcedHits,
              newlyPinned: ok.newlyPinned,
            });
            break; // prefer space/best terminator first
          }
        }
      }
    } else {
      // Starting a new word (or right after punctuation '.', ',', '?' -> prepend space!)
      const leadSp = afterPunct ? ' ' : '';
      if (afterPunct) {
        const okSp = checkExtension(p, t, dk, gs.c2q, gs.q2c, ' ');
        if (okSp) {
          validWords.push({ display: '␣ (space)', insert: ' ', rank: -15, forcedHits: okSp.forcedHits, newlyPinned: okSp.newlyPinned });
        }
      }
      if (t === 0) {
        for (const dch of '123456789') {
          const ext = `${dch}. `;
          const ok = checkExtension(p, t, dk, gs.c2q, gs.q2c, ext);
          if (ok) {
            validWords.push({ display: ext, insert: ext, rank: -10, forcedHits: ok.forcedHits, newlyPinned: ok.newlyPinned });
          }
        }
      }
      // Scan top frequent English words
      const validFirstSet = new Set(validChars.map(x => x.ch));
      if (!afterPunct || validFirstSet.has(' ')) {
        for (let i = 0; i < Math.min(WORDS.length, 6000) && validWords.length < 45; i++) {
          const w = WORDS[i];
          const firstCh = isSentenceStart ? w[0].toUpperCase() : w[0];
          if (!afterPunct && !validFirstSet.has(firstCh)) continue;
          const fullW = leadSp + firstCh + w.slice(1);
          const endsAtL = t + fullW.length === p.ct.length;
          const terms = endsAtL ? [''] : [' ', ',', '.', '?'];
          for (const term of terms) {
            const ext = fullW + term;
            const ok = checkExtension(p, t, dk, gs.c2q, gs.q2c, ext);
            if (ok) {
              validWords.push({
                display: afterPunct ? `␣${ext.slice(1)}` : ext,
                insert: ext,
                rank: i,
                forcedHits: ok.forcedHits,
                newlyPinned: ok.newlyPinned,
              });
              break;
            }
          }
        }
      }
    }

    // Prioritize completions that match forced repeat hits, then frequency
    validWords.sort((a, b) => (b.forcedHits - a.forcedHits) || (a.rank - b.rank));
    return { chars: validChars, words: validWords.slice(0, 30), partial, isStartOfWord, t };
  }

  // -------------------------------------------------------------------------
  // 7. Optional In-Browser LLM Reranker (Transformers.js Xenova/gpt2)
  // -------------------------------------------------------------------------
  let llmReqId = 0;
  async function loadBrowserLLM() {
    if (state.llm || state.llmLoading) return;
    state.llmLoading = true;
    const btn = document.getElementById('btn-load-llm');
    const badge = document.getElementById('llm-status');
    btn.disabled = true;
    btn.textContent = 'Loading GPT-2...';
    badge.textContent = 'Downloading Xenova/gpt2...';
    badge.className = 'badge gold';
    try {
      const mod = await import('https://cdn.jsdelivr.net/npm/@huggingface/transformers@3.4.0');
      mod.env.allowLocalModels = false;
      const onProgress = info => {
        if (info.status === 'progress' && typeof info.progress === 'number') {
          badge.textContent = `Downloading GPT-2 (${Math.round(info.progress)}%)`;
        }
      };
      const tokenizer = await mod.AutoTokenizer.from_pretrained('Xenova/gpt2');
      const model = await mod.AutoModelForCausalLM.from_pretrained('Xenova/gpt2', {
        dtype: 'q8',
        model_file_name: 'decoder_model_merged',
        progress_callback: onProgress,
      });
      state.llm = { tokenizer, model };
      btn.textContent = 'Browser LLM Active';
      badge.textContent = 'GPT-2 Browser Reranker';
      badge.className = 'badge green';
      showToast('Loaded Xenova/gpt2 in browser — valid completions are now LLM-ranked!');
      render();
    } catch (err) {
      console.error(err);
      btn.disabled = false;
      btn.textContent = 'Load Browser LLM';
      badge.textContent = 'Offline Trie (25k words)';
      badge.className = 'badge';
      showToast('Could not load browser LLM (offline or blocked CDN). Offline trie still active.');
    } finally {
      state.llmLoading = false;
    }
  }

  async function rerankWordsWithLLM(prefix, words, reqId) {
    if (!state.llm || !words.length) return;
    const { tokenizer, model } = state.llm;
    const topSlice = words.slice(0, 12);
    const scored = [];
    for (const item of topSlice) {
      if (reqId !== llmReqId) return; // stale cursor
      const fullText = prefix + item.insert.trimEnd();
      try {
        const inputs = await tokenizer(fullText);
        const out = await model(inputs);
        const logits = out.logits.data;
        const ids = inputs.input_ids.data;
        const vocab = out.logits.dims[2];
        const seqLen = out.logits.dims[1];
        let lpSum = 0;
        for (let pos = 0; pos < seqLen - 1; pos++) {
          const offset = pos * vocab;
          let maxV = -Infinity;
          for (let v = 0; v < vocab; v++) {
            const val = logits[offset + v];
            if (val > maxV) maxV = val;
          }
          let sumExp = 0;
          for (let v = 0; v < vocab; v++) sumExp += Math.exp(logits[offset + v] - maxV);
          const target = Number(ids[pos + 1]);
          lpSum += (logits[offset + target] - maxV) - Math.log(sumExp);
        }
        scored.push({ ...item, llmScore: lpSum / Math.max(1, fullText.length) });
      } catch {
        scored.push({ ...item, llmScore: -99 });
      }
    }
    if (reqId !== llmReqId) return;
    scored.sort((a, b) => b.llmScore - a.llmScore);
    renderWordList(scored, true);
  }

  // -------------------------------------------------------------------------
  // 8. Rendering
  // -------------------------------------------------------------------------
  function renderWordList(words, hasLlm = false) {
    const el = document.getElementById('valid-words');
    const lbl = document.getElementById('word-count-label');
    lbl.textContent = `${words.length} shown`;
    if (!words.length) {
      el.innerHTML = '<div style="font-size:12px;color:var(--muted);padding:6px;">No dictionary completions match current constraints.</div>';
      return;
    }
    el.innerHTML = '';
    for (const w of words) {
      const row = document.createElement('div');
      row.className = 'word-row';
      const meta = hasLlm && w.llmScore !== undefined
        ? `GPT-2: ${w.llmScore.toFixed(2)}/ch`
        : (w.forcedHits > 0 ? `${w.forcedHits} repeat hit${w.forcedHits > 1 ? 's' : ''}` : `+${w.newlyPinned} cards`);
      row.innerHTML = `<span>${escapeHtml(w.display)}</span><span class="w-meta">${meta}</span>`;
      row.addEventListener('click', () => insertText(w.insert));
      el.appendChild(row);
    }
  }

  function escapeHtml(s) {
    return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }

  // Persistent DOM cache so keystrokes update cells in-place (~0.3ms instead of rebuilding 1,000+ nodes)
  let domCache = { panels: {}, deckCells: [] };
  let suggestTimer = null;
  let llmTimer = null;

  function buildStaticDOM() {
    const listEl = document.getElementById('panels-list');
    listEl.innerHTML = '';
    domCache.panels = {};

    for (const p of state.panels) {
      const card = document.createElement('div');
      card.className = 'panel-card';
      card.addEventListener('click', () => {
        if (state.activeId !== p.id) {
          state.activeId = p.id;
          render();
        }
      });

      const meta = document.createElement('div');
      meta.className = 'panel-meta';
      const titleWrap = document.createElement('div');
      const idSpan = document.createElement('span');
      idSpan.className = 'panel-id';
      idSpan.textContent = p.id;
      const lenSpan = document.createElement('span');
      lenSpan.style.cssText = 'color:var(--muted);font-size:12px;margin-left:5px;';
      titleWrap.append(idSpan, lenSpan);

      const badgesWrap = document.createElement('div');
      badgesWrap.className = 'badges';
      const bPin = document.createElement('span');
      bPin.className = 'badge';
      const bRep = document.createElement('span');
      bRep.className = 'badge gold';
      bRep.textContent = `${p.reps.size} reps`;
      const bForced = document.createElement('span');
      bForced.className = 'badge cyan';
      bForced.style.display = 'none';
      const bConf = document.createElement('span');
      bConf.className = 'badge red';
      bConf.style.display = 'none';
      badgesWrap.append(bPin, bRep, bForced, bConf);
      meta.append(titleWrap, badgesWrap);
      card.appendChild(meta);

      const cellsWrap = document.createElement('div');
      cellsWrap.className = 'cells-wrap';
      const cellNodes = new Array(p.ct.length);
      for (let t = 0; t < p.ct.length; t++) {
        const cell = document.createElement('div');
        const ptSpan = document.createElement('span');
        ptSpan.className = 'cell-pt';
        const ctSpan = document.createElement('span');
        ctSpan.className = 'cell-ct';
        ctSpan.textContent = String(p.ct[t]);
        cell.append(ptSpan, ctSpan);
        cellsWrap.appendChild(cell);
        cellNodes[t] = { cell, ptSpan, lastCls: '', lastPt: '', lastTitle: '' };
      }
      card.appendChild(cellsWrap);
      listEl.appendChild(card);
      domCache.panels[p.id] = { card, lenSpan, bPin, bForced, bConf, cellNodes };
    }

    // Build 83-card D0 deck grid once
    if (domCache.deckCells.length !== 83) {
      const grid = document.getElementById('deck-grid');
      grid.innerHTML = '';
      domCache.deckCells = [];
      for (let q = 0; q < 83; q++) {
        const cell = document.createElement('div');
        cell.className = 'd-cell';
        const dq = document.createElement('span');
        dq.className = 'dq';
        dq.textContent = String(q);
        const dc = document.createElement('span');
        dc.className = 'dc';
        dc.textContent = '·';
        cell.append(dq, dc);
        grid.appendChild(cell);
        domCache.deckCells.push({ cell, dc, lastCls: 'd-cell', lastText: '·', lastTitle: '' });
      }
    }
  }

  function updateGuidedSidebar(gs) {
    const activeP = state.panels.find(x => x.id === state.activeId);
    const sug = computeGuidedSuggestions(gs);
    const cursorInfo = document.getElementById('cursor-info');
    if (activeP) {
      const f = gs.forcedChains[activeP.id] || '';
      cursorInfo.innerHTML = `Active: <strong>${escapeHtml(activeP.id)}</strong> pos <strong>${sug.t}/${activeP.ct.length}</strong>` +
        (sug.t < activeP.ct.length ? ` (CT=${activeP.ct[sug.t]})` : ' (complete)') +
        (f ? `<br/>Next forced chain: <strong style="color:var(--cyan);">${escapeHtml(f.slice(0, 24))}${f.length > 24 ? '…' : ''}</strong>` : '');
    }

    const charsEl = document.getElementById('valid-chars');
    charsEl.innerHTML = '';
    for (const item of sug.chars.slice(0, 32)) {
      const chip = document.createElement('button');
      chip.className = `chip${item.forced ? ' forced-chip' : ''}`;
      chip.textContent = item.ch === ' ' ? '␣' : item.ch;
      chip.title = item.forced ? `Forced by D₀: '${item.ch}'` : `Insert '${item.ch}'`;
      chip.addEventListener('click', () => insertText(item.ch));
      charsEl.appendChild(chip);
    }

    renderWordList(sug.words, false);
    clearTimeout(llmTimer);
    if (state.llm && activeP && sug.words.length > 1) {
      const reqId = ++llmReqId;
      const prefix = state.guesses[activeP.id] || '';
      const wordsSnap = sug.words;
      llmTimer = setTimeout(() => rerankWordsWithLLM(prefix, wordsSnap, reqId), 350);
    }
  }

  function render(immediateSuggestions = false) {
    const gs = computeGlobalState();
    const listEl = document.getElementById('panels-list');
    listEl.classList.toggle('hide-ct', !state.showCt);

    let totalConflicts = 0;
    for (const p of state.panels) totalConflicts += gs.conflicts[p.id].size;

    const banner = document.getElementById('status-banner');
    if (totalConflicts > 0) {
      banner.className = 'status-banner err';
      banner.textContent = `${totalConflicts} bijection conflict${totalConflicts > 1 ? 's' : ''} detected — hover over red cells to see the colliding panel & position.`;
    } else if (gs.pinnedCount === 83 && state.panels.every(p => (state.guesses[p.id] || '').length === p.ct.length)) {
      banner.className = 'status-banner ok';
      banner.textContent = 'SOLVED! All 83/83 cards of D₀ recovered with zero conflicts across all panels!';
    } else {
      banner.className = 'status-banner';
      banner.textContent = '';
    }

    for (const p of state.panels) {
      const dom = domCache.panels[p.id];
      if (!dom) continue;
      const g = state.guesses[p.id] || '';
      const forced = gs.forcedChains[p.id] || '';
      const pConf = gs.conflicts[p.id];
      const isActive = p.id === state.activeId;

      let pinnedInPanel = 0;
      for (const c of p.ct) if (gs.c2q[c] !== -1) pinnedInPanel++;
      const pct = Math.round((100 * pinnedInPanel) / p.ct.length);

      dom.card.className = `panel-card${isActive ? ' active' : ''}${pConf.size ? ' has-conflict' : ''}`;
      dom.lenSpan.textContent = `(${g.length}/${p.ct.length})`;
      dom.bPin.className = `badge${pct === 100 ? ' green' : ''}`;
      dom.bPin.textContent = `${pct}% pinned`;
      if (forced.length) {
        dom.bForced.style.display = '';
        dom.bForced.textContent = `+${forced.length} forced`;
      } else {
        dom.bForced.style.display = 'none';
      }
      if (pConf.size) {
        dom.bConf.style.display = '';
        dom.bConf.textContent = `${pConf.size} conflict${pConf.size > 1 ? 's' : ''}`;
      } else {
        dom.bConf.style.display = 'none';
      }

      const nodes = dom.cellNodes;
      for (let t = 0; t < p.ct.length; t++) {
        const nd = nodes[t];
        let cls = 'cell';
        let ptText = '·';
        let title = `${p.id} pos ${t} | CT=${p.ct[t]}`;

        if (p.reps.has(t)) {
          cls += ' rep';
          title += ' (repeat in panel)';
        }
        if (t < g.length) {
          ptText = g[t] === ' ' ? '␣' : g[t];
          if (pConf.has(t)) {
            cls += ' conflict';
            title += ` | CONFLICT: ${pConf.get(t)}`;
          } else {
            cls += ' typed';
          }
        } else if (t < g.length + forced.length) {
          const fch = forced[t - g.length];
          ptText = fch === ' ' ? '␣' : fch;
          cls += ' forced';
          title += ` | Forced '${fch}' by D₀ (press Tab)`;
        } else {
          cls += ' empty';
        }
        if (isActive && t === g.length) cls += ' cursor';

        if (nd.lastCls !== cls) { nd.cell.className = cls; nd.lastCls = cls; }
        if (nd.lastPt !== ptText) { nd.ptSpan.textContent = ptText; nd.lastPt = ptText; }
        if (nd.lastTitle !== title) { nd.cell.title = title; nd.lastTitle = title; }
      }
    }

    // Enable/disable action buttons based on actual solver readiness
    const activeP = state.panels.find(x => x.id === state.activeId);
    const activeG = activeP ? (state.guesses[activeP.id] || '') : '';
    const activeForced = activeP ? (gs.forcedChains[activeP.id] || '') : '';
    const anyForced = state.panels.some(p => (gs.forcedChains[p.id] || '').length > 0 && gs.conflicts[p.id].size === 0);
    const anyComplete = state.panels.some(p => (state.guesses[p.id] || '').length === p.ct.length && gs.conflicts[p.id].size === 0);
    const anyIncomplete = state.panels.some(p => (state.guesses[p.id] || '').length < p.ct.length);
    let activePinnedInPanel = 0;
    if (activeP) {
      for (const c of activeP.ct) if (gs.c2q[c] !== -1) activePinnedInPanel++;
    }
    const activePinnedFrac = activeP ? activePinnedInPanel / activeP.ct.length : 0;

    const btnAccept = document.getElementById('btn-accept-forced');
    btnAccept.disabled = !activeForced.length || (activeP && gs.conflicts[activeP.id].size > 0);
    btnAccept.title = btnAccept.disabled
      ? 'No forced characters at current cursor'
      : `Accept ${activeForced.length} forced character${activeForced.length > 1 ? 's' : ''} (Tab)`;

    const btnCascade = document.getElementById('btn-cascade-all');
    btnCascade.disabled = !anyForced;
    btnCascade.title = anyForced
      ? 'Accept all currently forced characters across every panel'
      : 'No forced characters available across panels yet';

    const btnAutoPanel = document.getElementById('btn-auto-panel');
    const canAutoPanel = Boolean(
      activeP &&
      activeG.length < activeP.ct.length &&
      gs.conflicts[activeP.id].size === 0 &&
      (activePinnedFrac >= 0.40 || gs.pinnedCount >= 35)
    );
    btnAutoPanel.disabled = !canAutoPanel;
    btnAutoPanel.title = canAutoPanel
      ? `Run browser word-trie beam to finish ${activeP.id}`
      : 'Pin at least ~40% of this panel (or 35+ cards globally) to enable Auto-Finish';

    const btnAutoAll = document.getElementById('btn-auto-all');
    const canAutoAll = Boolean((anyComplete || gs.pinnedCount >= 40) && anyIncomplete && totalConflicts === 0);
    btnAutoAll.disabled = !canAutoAll;
    btnAutoAll.title = canAutoAll
      ? 'Animated cascade: auto-solve all remaining panels'
      : 'Solve at least 1 panel (or pin 40+ cards with 0 conflicts) to enable Auto-Solve Rest';

    // Debounce Guided Guess word search during rapid typing (instant on click/load)
    clearTimeout(suggestTimer);
    if (immediateSuggestions) {
      updateGuidedSidebar(gs);
    } else {
      suggestTimer = setTimeout(() => updateGuidedSidebar(computeGlobalState()), 80);
    }

    // Update live green/red progress bar against hidden ground truth (when available)
    const truthWrap = document.getElementById('truth-progress-wrap');
    if (state.truePt) {
      truthWrap.style.display = 'flex';
      let total = 0, okCnt = 0, errCnt = 0;
      for (const p of state.panels) {
        const g = state.guesses[p.id] || '';
        const truth = state.truePt[p.id] || '';
        total += p.ct.length;
        for (let i = 0; i < g.length && i < truth.length; i++) {
          if (g[i] === truth[i]) okCnt++;
          else errCnt++;
        }
      }
      const okPct = total ? (100 * okCnt) / total : 0;
      const errPct = total ? (100 * errCnt) / total : 0;
      document.getElementById('truth-bar-ok').style.width = `${okPct}%`;
      document.getElementById('truth-bar-err').style.width = `${errPct}%`;
      document.getElementById('truth-progress-label').textContent =
        errCnt > 0 ? `${okCnt}✓ ${errCnt}✗ / ${total}` : `${okCnt} / ${total}`;
      truthWrap.title = `Correct: ${okCnt} | Incorrect: ${errCnt} | Remaining: ${total - okCnt - errCnt}`;
    } else {
      truthWrap.style.display = 'none';
    }

    // Update 83-card D0 deck grid in-place
    document.getElementById('pinned-badge').textContent = `${gs.pinnedCount} / 83 pinned`;
    document.getElementById('deck-progress-bar').style.width = `${(100 * gs.pinnedCount) / 83}%`;
    for (let q = 0; q < 83; q++) {
      const c = gs.q2c[q];
      const dc = domCache.deckCells[q];
      const cls = `d-cell${c !== -1 ? ' pinned' : ''}${q === gs.autoLastQ ? ' auto-last' : ''}`;
      const txt = c !== -1 ? String(c) : '·';
      const title = c !== -1 ? `D0[${q}] = ${c} (pinned at ${gs.qSource[q]})` : `D0[${q}] = unknown`;
      if (dc.lastCls !== cls) { dc.cell.className = cls; dc.lastCls = cls; }
      if (dc.lastText !== txt) { dc.dc.textContent = txt; dc.lastText = txt; }
      if (dc.lastTitle !== title) { dc.cell.title = title; dc.lastTitle = title; }
    }

    // Render checkpoints
    const cpEl = document.getElementById('checkpoints-list');
    if (!state.checkpoints.length) {
      cpEl.innerHTML = '<div style="font-size:12px;color:var(--muted);">No saved snapshots yet. Save before trying a risky crib!</div>';
    } else {
      cpEl.innerHTML = '';
      state.checkpoints.forEach((cp, idx) => {
        const row = document.createElement('div');
        row.className = 'cp-row';
        row.innerHTML = `<span>${escapeHtml(cp.name)} <span style="color:var(--muted);">(${cp.pinnedCount}/83)</span></span>`;
        const btns = document.createElement('div');
        btns.style.display = 'flex';
        btns.style.gap = '4px';
        const restoreBtn = document.createElement('button');
        restoreBtn.textContent = 'Restore';
        restoreBtn.style.padding = '2px 7px';
        restoreBtn.style.fontSize = '11px';
        restoreBtn.addEventListener('click', () => {
          pushUndo();
          state.guesses = { ...cp.guesses };
          render();
          showToast(`Restored "${cp.name}"`);
        });
        const delBtn = document.createElement('button');
        delBtn.textContent = '×';
        delBtn.style.padding = '2px 6px';
        delBtn.style.fontSize = '11px';
        delBtn.addEventListener('click', () => {
          state.checkpoints.splice(idx, 1);
          render();
        });
        btns.append(restoreBtn, delBtn);
        row.appendChild(btns);
        cpEl.appendChild(row);
      });
    }
  }

  // -------------------------------------------------------------------------
  // 9. Editing Actions
  // -------------------------------------------------------------------------
  function pushUndo() {
    state.undoStack.push({ ...state.guesses });
    if (state.undoStack.length > 100) state.undoStack.shift();
  }

  function insertText(str) {
    const p = state.panels.find(x => x.id === state.activeId);
    if (!p) return;
    const cur = state.guesses[p.id] || '';
    const room = p.ct.length - cur.length;
    if (room <= 0) return;
    pushUndo();
    state.guesses[p.id] = cur + str.slice(0, room);
    render();
  }

  function backspace() {
    const p = state.panels.find(x => x.id === state.activeId);
    if (!p) return;
    const cur = state.guesses[p.id] || '';
    if (!cur.length) return;
    pushUndo();
    state.guesses[p.id] = cur.slice(0, -1);
    render();
  }

  function acceptForcedActive() {
    const gs = computeGlobalState();
    const p = state.panels.find(x => x.id === state.activeId);
    if (!p) return;
    const f = gs.forcedChains[p.id] || '';
    if (!f.length) {
      showToast('No forced characters at current cursor.');
      return;
    }
    insertText(f);
  }

  function cascadeAllPanels() {
    let totalAdded = 0;
    pushUndo();
    for (let round = 0; round < 10; round++) {
      const gs = computeGlobalState();
      let roundAdded = 0;
      for (const p of state.panels) {
        const f = gs.forcedChains[p.id] || '';
        if (f.length > 0 && gs.conflicts[p.id].size === 0) {
          state.guesses[p.id] = (state.guesses[p.id] || '') + f;
          roundAdded += f.length;
        }
      }
      totalAdded += roundAdded;
      if (roundAdded === 0) break;
    }
    if (totalAdded === 0) {
      state.undoStack.pop();
      showToast('No forced characters available to cascade.');
    } else {
      showToast(`Cascaded ${totalAdded} forced characters across panels!`);
      render();
    }
  }

  function loadCiphertexts(ctMap, truePt = null, trueD0 = null) {
    state.panels = Object.entries(ctMap).map(([id, ct]) => {
      const seen = new Set();
      const reps = new Set();
      ct.forEach((c, i) => {
        if (seen.has(c)) reps.add(i);
        else seen.add(c);
      });
      return { id, ct, reps };
    });
    state.guesses = {};
    for (const p of state.panels) state.guesses[p.id] = '';
    state.activeId = state.panels[0]?.id || null;
    state.truePt = truePt;
    state.trueD0 = trueD0;
    state.undoStack = [];
    state.checkpoints = [];
    buildStaticDOM();
    render(true);
  }

  function loadPreset(key, seedStr = String(Math.floor(Math.random() * 1e9))) {
    const pts = PRESETS[key] || PRESETS.noita;
    const d0 = randomDeck(seedStr);
    const ctMap = {};
    for (const [k, v] of Object.entries(pts)) ctMap[k] = encryptText(v, d0);
    loadCiphertexts(ctMap, pts, d0);
    showToast(`Loaded "${key}" with fresh random D₀ (seed ${seedStr})`);
  }

  // -------------------------------------------------------------------------
  // 10. Create / Encrypt & Import / Share
  // -------------------------------------------------------------------------
  function parseCreateMessages() {
    const raw = document.getElementById('create-input').value.split(/\r?\n/).map(s => s.trimEnd()).filter(s => s.length > 0);
    const pts = {};
    raw.forEach((line, idx) => {
      const m = line.match(/^([A-Za-z0-9_-]{1,8}):\s*(.*)$/);
      if (m) pts[m[1]] = m[2];
      else pts[`M${idx + 1}`] = line;
    });
    return pts;
  }

  function updateCreatePreview() {
    const errEl = document.getElementById('create-error');
    const prevEl = document.getElementById('ct-preview');
    const hashEl = document.getElementById('create-d0-hash');
    errEl.textContent = '';
    try {
      const pts = parseCreateMessages();
      if (!Object.keys(pts).length) throw new Error('Enter at least one message.');
      const seed = document.getElementById('create-seed').value.trim() || '20261220';
      const d0 = randomDeck(seed);
      const ctMap = {};
      const lines = [];
      for (const [k, v] of Object.entries(pts)) {
        for (const ch of v) {
          if (INV_ALPH[ch] === undefined) {
            throw new Error(`Panel ${k}: character ${JSON.stringify(ch)} is not in the 83-char Noita alphabet (a-z A-Z 0-9 . , ? space).`);
          }
        }
        ctMap[k] = encryptText(v, d0);
        lines.push(`${k} (len=${String(ctMap[k].length).padStart(3)}): [${ctMap[k].join(', ')}]`);
      }
      prevEl.textContent = lines.join('\n');
      hashEl.textContent = `D₀ seed=${seed} | ${Object.keys(ctMap).length} panels`;
      return { pts, d0, ctMap };
    } catch (e) {
      errEl.textContent = e.message;
      prevEl.textContent = '';
      hashEl.textContent = '';
      return null;
    }
  }

  function parseImportedCT(text) {
    const trimmed = text.trim();
    if (!trimmed) throw new Error('Paste ciphertexts first.');
    if (trimmed.startsWith('{')) {
      const obj = JSON.parse(trimmed);
      for (const [k, arr] of Object.entries(obj)) {
        if (!Array.isArray(arr) || arr.some(x => typeof x !== 'number' || x < 0 || x > 82)) {
          throw new Error(`Invalid ciphertext array for ${k}`);
        }
      }
      return obj;
    }
    const ctMap = {};
    for (const line of trimmed.split(/\r?\n/)) {
      const m = line.match(/^\s*([A-Za-z0-9_-]+)(?:\s*\([^)]*\))?\s*:\s*\[([^\]]+)\]/);
      if (!m) continue;
      const nums = m[2].split(',').map(s => parseInt(s.trim(), 10));
      if (nums.some(n => Number.isNaN(n) || n < 0 || n > 82)) {
        throw new Error(`Invalid number in panel ${m[1]}`);
      }
      ctMap[m[1]] = nums;
    }
    if (!Object.keys(ctMap).length) throw new Error('Could not parse any panel lines (expected "M1: [52, 63, ...]" or JSON).');
    return ctMap;
  }

  function showToast(msg) {
    const t = document.getElementById('toast');
    t.textContent = msg;
    t.classList.add('show');
    clearTimeout(showToast._tm);
    showToast._tm = setTimeout(() => t.classList.remove('show'), 2800);
  }

  // -------------------------------------------------------------------------
  // 11. Event Wiring
  // -------------------------------------------------------------------------
  function setMode(mode) {
    document.getElementById('solve-view').style.display = mode === 'solve' ? 'grid' : 'none';
    document.getElementById('create-view').style.display = mode === 'create' ? 'block' : 'none';
    document.getElementById('btn-mode-solve').classList.toggle('active', mode === 'solve');
    document.getElementById('btn-mode-create').classList.toggle('active', mode === 'create');
    if (mode === 'create') updateCreatePreview();
  }

  document.getElementById('btn-mode-solve').addEventListener('click', () => setMode('solve'));
  document.getElementById('btn-mode-create').addEventListener('click', () => setMode('create'));

  document.getElementById('preset-select').addEventListener('change', e => {
    setMode('solve');
    loadPreset(e.target.value);
  });

  document.getElementById('btn-reroll-d0').addEventListener('click', () => {
    setMode('solve');
    loadPreset(document.getElementById('preset-select').value);
  });

  function runBeamOpeningSuggestions() {
    const gs = computeGlobalState();
    const p = state.panels.find(x => x.id === state.activeId);
    if (!p) return;
    const g = state.guesses[p.id] || '';
    const startT = g.length;
    if (startT >= p.ct.length) {
      showToast('Active panel is already complete!');
      return;
    }
    // Search forward ~12 chars (or through the next repeat)
    let targetEnd = Math.min(p.ct.length, startT + 12);
    for (let t = startT + 4; t < Math.min(p.ct.length, startT + 16); t++) {
      if (p.reps.has(t) || gs.c2q[p.ct[t]] !== -1) {
        targetEnd = Math.max(targetEnd, t + 1);
        break;
      }
    }
    const { mode, node } = inferCursorModeNode(g);
    const t0 = performance.now();
    const results = jsBeamSearch(p.ct, startT, targetEnd, gs.panelDecks[p.id], gs.c2q, gs.q2c, mode, node, 500, false);
    const dt = ((performance.now() - t0) / 1000).toFixed(2);
    if (!results.length) {
      showToast(`No valid beam continuations found (${dt}s) — check for conflicts or try another panel.`);
      return;
    }
    // Deduplicate completed-word prefixes for clean clickable suggestions
    const seen = new Set();
    const items = [];
    for (const r of results) {
      const sp = r.text.lastIndexOf(' ');
      const ext = sp >= 2 ? r.text.slice(0, sp + 1) : r.text;
      if (seen.has(ext)) continue;
      seen.add(ext);
      items.push({ display: `★ ${ext}`, insert: ext, forcedHits: 0, newlyPinned: ext.length });
      if (items.length >= 20) break;
    }
    renderWordList(items, false);
    showToast(`Found ${items.length} beam openings for ${p.id} in ${dt}s! Click one in Guided Guess.`);
    if (state.llm && items.length > 1) {
      const reqId = ++llmReqId;
      rerankWordsWithLLM(g, items, reqId);
    }
  }

  function autoFinishActivePanel() {
    const gs = computeGlobalState();
    const p = state.panels.find(x => x.id === state.activeId);
    if (!p) return;
    const g = state.guesses[p.id] || '';
    if (g.length >= p.ct.length) {
      showToast('Active panel is already complete!');
      return;
    }
    const btn = document.getElementById('btn-auto-panel');
    btn.disabled = true;
    btn.textContent = 'Solving...';
    setTimeout(() => {
      try {
        const { mode, node } = inferCursorModeNode(g);
        const t0 = performance.now();
        const results = jsBeamSearch(p.ct, g.length, p.ct.length, gs.panelDecks[p.id], gs.c2q, gs.q2c, mode, node, 1000, true);
        const dt = ((performance.now() - t0) / 1000).toFixed(2);
        if (!results.length) {
          showToast(`Could not auto-finish ${p.id} (${dt}s) — pin a few more cards or check for an earlier typo.`);
        } else {
          pushUndo();
          state.guesses[p.id] = g + results[0].text;
          showToast(`Auto-finished ${p.id} in ${dt}s!`);
        }
      } finally {
        btn.textContent = 'Auto-Finish Panel';
        render();
      }
    }, 15);
  }

  async function autoSolveRemainingPanels() {
    const btn = document.getElementById('btn-auto-all');
    btn.disabled = true;
    btn.textContent = 'Solving...';
    pushUndo();
    let solvedCount = 0;
    const skipped = new Set();
    try {
      await new Promise(r => setTimeout(r, 15));
      for (let step = 0; step < state.panels.length; step++) {
        const gs = computeGlobalState();
        const rem = state.panels
          .filter(p => (state.guesses[p.id] || '').length < p.ct.length && !skipped.has(p.id))
          .map(p => {
            let pin = 0;
            for (const c of p.ct) if (gs.c2q[c] !== -1) pin++;
            return { p, frac: pin / p.ct.length, pin };
          })
          .sort((a, b) => (b.frac >= 0.65) - (a.frac >= 0.65) || b.pin - a.pin);

        if (!rem.length) break;
        let solvedOne = false;
        for (const cand of rem) {
          if (cand.frac < 0.25 && gs.pinnedCount < 25) continue;
          btn.textContent = `Solving ${cand.p.id}...`;
          await new Promise(r => setTimeout(r, 10));
          const g = state.guesses[cand.p.id] || '';
          const { mode, node } = inferCursorModeNode(g);
          const results = jsBeamSearch(cand.p.ct, g.length, cand.p.ct.length, gs.panelDecks[cand.p.id], gs.c2q, gs.q2c, mode, node, 1200, true);
          if (results.length) {
            state.activeId = cand.p.id;
            state.guesses[cand.p.id] = g + results[0].text;
            solvedCount++;
            solvedOne = true;
            render(true);
            await new Promise(r => setTimeout(r, 200));
            break;
          } else {
            skipped.add(cand.p.id);
          }
        }
        if (!solvedOne) break;
      }
      const finalGs = computeGlobalState();
      if (solvedCount > 0) {
        showToast(`Auto-solved ${solvedCount} panel${solvedCount > 1 ? 's' : ''} (${finalGs.pinnedCount}/83 cards pinned)!`);
      } else {
        state.undoStack.pop();
        showToast('Could not auto-solve remaining panels — check for an earlier typo or a word outside the 25k list.');
      }
    } finally {
      btn.textContent = 'Auto-Solve Rest';
      render(true);
    }
  }

  document.getElementById('btn-accept-forced').addEventListener('click', acceptForcedActive);
  document.getElementById('btn-cascade-all').addEventListener('click', cascadeAllPanels);
  document.getElementById('btn-beam-opening').addEventListener('click', runBeamOpeningSuggestions);
  document.getElementById('btn-auto-panel').addEventListener('click', autoFinishActivePanel);
  document.getElementById('btn-auto-all').addEventListener('click', autoSolveRemainingPanels);
  document.getElementById('btn-undo').addEventListener('click', () => {
    if (!state.undoStack.length) return;
    state.guesses = state.undoStack.pop();
    render();
  });
  document.getElementById('btn-clear-panel').addEventListener('click', () => {
    if (!state.activeId) return;
    pushUndo();
    state.guesses[state.activeId] = '';
    render();
  });
  document.getElementById('btn-reset-all').addEventListener('click', () => {
    pushUndo();
    for (const p of state.panels) state.guesses[p.id] = '';
    render();
  });
  document.getElementById('chk-show-ct').addEventListener('change', e => {
    state.showCt = e.target.checked;
    render();
  });

  document.getElementById('btn-save-cp').addEventListener('click', () => {
    const gs = computeGlobalState();
    const activeG = (state.guesses[state.activeId] || '').slice(0, 18) || 'empty';
    state.checkpoints.push({
      name: `${state.activeId}: "${activeG}"`,
      guesses: { ...state.guesses },
      pinnedCount: gs.pinnedCount,
    });
    render();
  });

  document.getElementById('btn-share').addEventListener('click', () => {
    const ctMap = {};
    for (const p of state.panels) ctMap[p.id] = p.ct;
    const encoded = btoa(JSON.stringify(ctMap));
    const url = `${location.origin}${location.pathname}#ct=${encoded}`;
    navigator.clipboard?.writeText(url).then(
      () => showToast('Copied shareable challenge URL to clipboard!'),
      () => { location.hash = `ct=${encoded}`; showToast('Updated URL hash — copy from your address bar!'); }
    );
  });

  document.getElementById('btn-load-llm').addEventListener('click', loadBrowserLLM);

  // Create view buttons
  document.getElementById('btn-rand-seed').addEventListener('click', () => {
    document.getElementById('create-seed').value = String(Math.floor(Math.random() * 1e9));
    updateCreatePreview();
  });
  document.getElementById('btn-encrypt-preview').addEventListener('click', updateCreatePreview);
  document.getElementById('create-input').addEventListener('input', updateCreatePreview);
  document.getElementById('btn-copy-ct').addEventListener('click', () => {
    const txt = document.getElementById('ct-preview').textContent;
    if (!txt) return;
    navigator.clipboard?.writeText(txt).then(() => showToast('Copied encrypted CTs to clipboard!'));
  });
  document.getElementById('btn-play-created').addEventListener('click', () => {
    const res = updateCreatePreview();
    if (!res) return;
    setMode('solve');
    loadCiphertexts(res.ctMap, res.pts, res.d0);
    showToast('Challenge loaded! Plaintexts & D₀ are hidden.');
  });
  document.getElementById('btn-import-ct').addEventListener('click', () => {
    try {
      const ctMap = parseImportedCT(document.getElementById('import-ct-input').value);
      setMode('solve');
      loadCiphertexts(ctMap, null, null);
      showToast(`Imported ${Object.keys(ctMap).length} ciphertext panels!`);
    } catch (e) {
      showToast(e.message);
    }
  });

  // Global keyboard handler in Solve mode
  document.addEventListener('keydown', e => {
    if (document.getElementById('solve-view').style.display === 'none') return;
    const tag = document.activeElement?.tagName;
    if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;

    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'z') {
      e.preventDefault();
      if (state.undoStack.length) {
        state.guesses = state.undoStack.pop();
        render();
      }
      return;
    }
    if (e.key === 'Tab') {
      e.preventDefault();
      acceptForcedActive();
      return;
    }
    if (e.key === 'Backspace') {
      e.preventDefault();
      backspace();
      return;
    }
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault();
      const idx = state.panels.findIndex(x => x.id === state.activeId);
      if (idx !== -1) {
        const next = (idx + (e.key === 'ArrowDown' ? 1 : -1) + state.panels.length) % state.panels.length;
        state.activeId = state.panels[next].id;
        render();
      }
      return;
    }
    if (e.key.length === 1 && !e.ctrlKey && !e.metaKey && !e.altKey) {
      if (INV_ALPH[e.key] !== undefined) {
        e.preventDefault();
        insertText(e.key);
      }
    }
  });

  // Initialize Create textarea with Noita Eyes messages (one per line, no prefix)
  document.getElementById('create-input').value = Object.values(PRESETS.noita).join('\n');

  // Check URL hash for shared challenge, otherwise load Noita Eyes preset
  if (location.hash.startsWith('#ct=')) {
    try {
      const ctMap = JSON.parse(atob(location.hash.slice(4)));
      loadCiphertexts(ctMap, null, null);
      showToast('Loaded shared challenge from URL!');
    } catch {
      loadPreset('noita', '20261220');
    }
  } else {
    loadPreset('noita', '20261220');
  }
})();
