/* Eye-witness repository: table + CT/PT detail with isomorph highlighting.
   Pure browser code; the decoder is exported for Node smoke tests. */
(function (root, factory) {
	const api = factory();
	if (typeof module !== "undefined" && module.exports) module.exports = api;
	else root.WitnessRepo = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
	"use strict";

	const NAMES = ["E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5"];
	const MESSAGES = {"E1": [50, 66, 5, 48, 62, 13, 75, 29, 24, 61, 42, 70, 66, 62, 32, 14, 81, 8, 15, 78, 2, 29, 13, 49, 1, 80, 82, 40, 63, 81, 21, 19, 0, 40, 51, 65, 26, 14, 21, 70, 47, 44, 48, 42, 19, 48, 13, 47, 19, 49, 72, 31, 5, 24, 3, 43, 59, 67, 33, 49, 41, 60, 21, 26, 30, 5, 25, 20, 71, 11, 74, 56, 4, 74, 19, 71, 4, 51, 41, 43, 80, 72, 54, 63, 79, 81, 15, 16, 44, 31, 30, 12, 33, 57, 28, 13, 64, 43, 48], "W1": [80, 66, 5, 48, 62, 13, 75, 29, 24, 61, 42, 70, 66, 62, 32, 14, 81, 8, 15, 78, 2, 29, 13, 49, 1, 29, 11, 30, 52, 81, 21, 19, 0, 25, 26, 54, 20, 14, 21, 70, 47, 44, 48, 42, 19, 48, 13, 47, 19, 49, 44, 26, 59, 77, 64, 43, 79, 28, 72, 64, 1, 30, 73, 23, 67, 6, 33, 25, 64, 81, 68, 46, 17, 36, 13, 17, 21, 68, 13, 9, 46, 67, 57, 34, 62, 82, 15, 10, 73, 62, 2, 11, 65, 72, 37, 44, 10, 43, 68, 62, 9, 34, 18], "E2": [36, 66, 5, 48, 62, 13, 75, 29, 24, 61, 42, 70, 66, 62, 32, 14, 81, 8, 15, 78, 2, 29, 13, 49, 1, 69, 76, 52, 9, 48, 66, 80, 22, 64, 57, 40, 49, 78, 3, 16, 56, 19, 47, 40, 80, 6, 13, 64, 29, 49, 64, 63, 6, 49, 31, 13, 16, 10, 45, 24, 26, 77, 10, 60, 81, 61, 34, 54, 70, 21, 15, 4, 66, 77, 42, 37, 30, 22, 0, 11, 41, 72, 57, 20, 23, 57, 65, 41, 23, 18, 72, 42, 5, 3, 26, 78, 8, 5, 54, 45, 77, 25, 64, 61, 16, 44, 54, 51, 20, 63, 25, 11, 26, 45, 53, 60, 38, 34], "W2": [76, 66, 5, 49, 75, 54, 69, 46, 32, 1, 42, 60, 26, 48, 50, 80, 32, 24, 55, 61, 47, 12, 21, 12, 49, 54, 34, 25, 36, 15, 56, 55, 20, 9, 8, 62, 13, 82, 9, 44, 29, 60, 53, 82, 42, 80, 5, 43, 71, 3, 80, 77, 47, 78, 34, 25, 62, 18, 10, 49, 62, 64, 52, 81, 11, 66, 62, 13, 47, 17, 52, 70, 26, 23, 32, 31, 64, 23, 35, 32, 50, 6, 1, 25, 8, 37, 47, 43, 26, 76, 65, 68, 80, 17, 7, 45, 63, 14, 53, 63, 60, 16], "E3": [63, 66, 5, 49, 75, 54, 2, 60, 29, 40, 78, 47, 60, 75, 67, 71, 60, 2, 65, 7, 47, 14, 45, 74, 59, 41, 80, 13, 60, 13, 81, 22, 35, 50, 40, 39, 2, 59, 48, 31, 76, 2, 80, 75, 1, 56, 67, 11, 21, 8, 40, 65, 45, 75, 55, 39, 60, 42, 13, 3, 22, 57, 2, 6, 58, 9, 70, 1, 58, 56, 63, 68, 25, 79, 7, 20, 19, 64, 2, 66, 73, 30, 71, 16, 12, 30, 65, 37, 20, 13, 22, 63, 18, 46, 64, 59, 41, 81, 82, 22, 78, 36, 47, 17, 4, 6, 17, 5, 36, 79, 63, 1, 64, 69, 15, 43, 4, 58, 56, 31, 14, 64, 58, 18, 44, 78, 69, 1, 0, 46, 20, 71, 73, 25, 35, 8, 24], "W3": [34, 66, 5, 49, 75, 54, 23, 74, 11, 13, 28, 26, 19, 48, 67, 57, 37, 60, 34, 28, 74, 10, 17, 32, 11, 18, 19, 43, 19, 81, 42, 4, 62, 9, 46, 49, 32, 51, 76, 58, 4, 43, 47, 17, 67, 79, 21, 32, 44, 16, 30, 37, 26, 28, 41, 68, 57, 34, 51, 10, 69, 70, 8, 6, 46, 43, 18, 39, 47, 43, 15, 13, 33, 30, 35, 62, 37, 0, 37, 5, 38, 55, 37, 13, 40, 25, 9, 21, 11, 64, 5, 79, 42, 68, 11, 71, 11, 48, 3, 67, 61, 40, 22, 14, 35, 50, 61, 39, 11, 2, 66, 49, 51, 53, 17, 73, 36, 75, 74, 54, 24, 30, 54, 70], "E4": [27, 66, 5, 49, 75, 54, 2, 60, 29, 40, 2, 55, 9, 15, 59, 18, 68, 3, 36, 5, 47, 77, 44, 38, 1, 18, 28, 76, 4, 34, 60, 63, 58, 80, 17, 54, 79, 75, 48, 54, 55, 19, 62, 64, 14, 47, 51, 70, 75, 5, 11, 47, 45, 58, 68, 69, 79, 25, 38, 45, 73, 47, 68, 50, 34, 45, 78, 26, 79, 57, 4, 56, 22, 60, 18, 75, 43, 60, 59, 67, 63, 42, 49, 33, 40, 65, 79, 77, 7, 3, 26, 62, 31, 78, 26, 57, 69, 40, 4, 23, 26, 13, 67, 42, 38, 72, 11, 39, 65, 60, 25, 6, 80, 66, 68, 77, 59, 78, 19], "W4": [77, 66, 5, 49, 75, 54, 2, 60, 29, 40, 2, 55, 9, 15, 59, 18, 68, 3, 36, 5, 47, 60, 21, 80, 1, 72, 55, 16, 82, 35, 57, 19, 1, 66, 18, 27, 39, 17, 74, 81, 39, 14, 78, 0, 25, 65, 43, 66, 64, 38, 81, 23, 24, 50, 57, 30, 71, 75, 26, 68, 54, 57, 56, 50, 71, 73, 14, 21, 8, 32, 26, 63, 5, 37, 19, 43, 66, 47, 53, 34, 66, 23, 73, 31, 54, 38, 77, 67, 11, 63, 79, 6, 22, 21, 51, 69, 74, 21, 5, 17, 67, 37, 29, 21, 60, 14, 82, 44, 30, 4, 20, 42, 35, 1, 31, 54, 46, 20, 40, 30], "E5": [33, 66, 5, 49, 75, 54, 2, 60, 29, 40, 2, 55, 9, 15, 59, 18, 68, 3, 36, 5, 47, 33, 21, 59, 44, 18, 28, 76, 59, 34, 60, 63, 79, 27, 12, 54, 5, 49, 48, 54, 55, 52, 62, 72, 69, 10, 57, 22, 58, 48, 67, 53, 7, 34, 32, 30, 31, 19, 26, 8, 34, 46, 7, 30, 71, 55, 34, 75, 54, 9, 6, 60, 5, 23, 25, 45, 42, 80, 25, 12, 22, 76, 20, 51, 62, 21, 40, 9, 41, 10, 44, 73, 8, 33, 70, 73, 6, 31, 21, 72, 5, 40, 61, 51, 42, 66, 64, 74, 61, 25, 63, 42, 24, 41]};
	const NAME_INDEX = Object.fromEntries(NAMES.map((name, index) => [name, index]));
	const PALETTE = [
		"hsl( 12 80% 83%)", "hsl( 40 85% 80%)", "hsl( 68 70% 78%)",
		"hsl( 96 60% 80%)", "hsl(140 55% 80%)", "hsl(168 60% 78%)",
		"hsl(192 70% 80%)", "hsl(214 75% 84%)", "hsl(238 65% 85%)",
		"hsl(266 65% 85%)", "hsl(294 65% 86%)", "hsl(322 70% 86%)",
	];
	const FAILED_COLOR = "hsl(0 75% 86%)";
	const GROUP_COLOR = (index) => `hsl(${(index * 47) % 360} 70% 88%)`;

	function colorFor(index, satisfied) {
		return satisfied ? PALETTE[index % PALETTE.length] : FAILED_COLOR;
	}

	// ------------------------------ decoding ------------------------------
	function normalizeWitness(document) {
		const source = document && document.witness ? document.witness : document;
		const rows = Array.isArray(source) ? source
			: source && (source.operations || source.permutations || source.table);
		if (!Array.isArray(rows) || !rows.length || !Array.isArray(rows[0])) {
			throw new Error("Expected permutation rows or an object with an operations array.");
		}
		const size = rows[0].length;
		const operations = rows.map((row, index) => {
			if (!Array.isArray(row) || row.length !== size || new Set(row).size !== size
				|| row.some((value) => !Number.isInteger(value) || value < 0 || value >= size)) {
				throw new Error(`Row ${index} is not a permutation of 0..${size - 1}.`);
			}
			return row.slice();
		});
		const selectors = new Map();
		operations.forEach((row, symbol) => {
			if (selectors.has(row[0])) throw new Error(`Rows share selector ${row[0]}.`);
			selectors.set(row[0], symbol);
		});
		const decks = {};
		const decksValue = Array.isArray(source) ? undefined : source.initial_decks;
		if (decksValue !== undefined) {
			if (Array.isArray(decksValue) && decksValue.length === NAMES.length) {
				NAMES.forEach((name, index) => { decks[name] = decksValue[index].slice(); });
			} else if (decksValue && typeof decksValue === "object") {
				NAMES.forEach((name) => {
					decks[name] = (decksValue[name] || Array.from({ length: size }, (_, i) => i)).slice();
				});
			} else {
				throw new Error("initial_decks must be nine rows or a per-message object.");
			}
		} else {
			const deck = (!Array.isArray(source) && source.initial_deck)
				? source.initial_deck.slice()
				: Array.from({ length: size }, (_, index) => index);
			NAMES.forEach((name) => { decks[name] = deck.slice(); });
		}
		NAMES.forEach((name) => {
			const deck = decks[name];
			if (!Array.isArray(deck) || deck.length !== size || new Set(deck).size !== size
				|| deck.some((value) => !Number.isInteger(value) || value < 0 || value >= size)) {
				throw new Error(`Initial deck for ${name} is not a permutation of 0..${size - 1}.`);
			}
		});
		return { operations, selectors, decks, size };
	}

	function decodeWitness(document, messages = MESSAGES, names = NAMES) {
		const key = normalizeWitness(document);
		const plaintexts = {};
		const failures = [];
		let decoded = 0;
		let total = 0;
		names.forEach((name) => {
			const cards = messages[name];
			total += cards.length;
			const row = [];
			let deck = (key.decks[name] || Array.from({ length: key.size }, (_, i) => i)).slice();
			for (let column = 0; column < cards.length; column++) {
				const card = cards[column];
				const position = deck.indexOf(card);
				const symbol = key.selectors.get(position);
				if (position < 0 || symbol === undefined) {
					failures.push({ message: name, column, card, reason: position < 0 ? "card outside deck" : "no selector row" });
					break;
				}
				deck = key.operations[symbol].map((index) => deck[index]);
				if (deck[0] !== card) throw new Error(`Internal replay check failed at ${name}:${column}.`);
				row.push(symbol);
				decoded++;
			}
			plaintexts[name] = row;
		});
		return { plaintexts, failures, decoded, total, size: key.size, operations: key.operations.length };
	}

	function matchesSavedPlaintext(document, plaintexts) {
		const saved = document && document.plaintexts;
		if (!saved || typeof saved !== "object") return true;
		return NAMES.every((name) => {
			const stored = saved[name];
			if (!stored) return true;
			const actual = plaintexts[name];
			return stored.length === actual.length && stored.every((value, index) => Number(value) === actual[index]);
		});
	}

	// ---------------------------- highlighting ----------------------------
	function planIsomorphs(isomorphs) {
		const claimed = NAMES.map((name) => Array(MESSAGES[name].length).fill(null));
		const covers = NAMES.map((name) => Array.from({ length: MESSAGES[name].length }, () => []));
		isomorphs.forEach((check, index) => {
			const skips = check.skips || {};
			check.instances.forEach(([name, start]) => {
				const message = NAME_INDEX[name];
				const skipColumns = new Set(skips[`${name}@${start}`] || []);
				for (let offset = 0; offset < check.pattern.length; offset++) {
					const column = start + offset;
					if (column < 0 || column >= claimed[message].length) continue;
					covers[message][column].push(index);
					if (claimed[message][column] === null) {
						claimed[message][column] = { pattern: index, skipped: skipColumns.has(offset) };
					}
				}
			});
		});
		return { claimed, covers };
	}

	function planGroups(groups) {
		const claimed = NAMES.map((name) => Array(MESSAGES[name].length).fill(null));
		groups.forEach((group, index) => {
			group.forEach(([name, column]) => {
				const message = NAME_INDEX[name];
				if (claimed[message] && claimed[message][column] === null) {
					claimed[message][column] = { pattern: index, skipped: false };
				}
			});
		});
		return { claimed, covers: null };
	}

	function checkGroups(groups, plaintexts) {
		return groups.map((group) => group.length > 0 && group.every(([name, column]) =>
			plaintexts[name] && Number.isInteger(plaintexts[name][column])
			&& plaintexts[name][column] === plaintexts[group[0][0]]?.[group[0][1]]));
	}

	function checkPatterns(patterns, plaintexts) {
		return patterns.map((check) => {
			const failed = [];
			for (let offset = 0; offset < check.pattern.length; offset++) {
				const values = check.instances
					.filter(([name, start]) => !(check.skips?.[`${name}@${start}`] || []).includes(offset))
					.map(([name, start]) => plaintexts[name]?.[start + offset]);
				if (values.some((value) => !Number.isInteger(value)) || new Set(values).size > 1) failed.push(offset);
			}
			return { ...check, satisfied: failed.length === 0, failed_columns: failed,
				columns: check.pattern.length, satisfied_columns: check.pattern.length - failed.length };
		});
	}

	function deckLabels(deckstyle) {
		return {
			initial_decks: deckstyle.startsWith("per-message") ? "Per-message" : "Shared",
			row_order: deckstyle.endsWith("ordered") ? "Selector-sorted" : "Unsorted",
		};
	}

	function displayName(entry) {
		return `${entry.symbols}-symbol · ${deckLabels(entry.deckstyle).initial_decks} decks`;
	}

	// ------------------------------- table --------------------------------
	function init() {
		if (typeof document === "undefined") return;
		const tableBody = document.getElementById("witness-rows");
		if (!tableBody) return;
		const state = { manifest: null, entries: [], sort: { key: "symbols", dir: 1 }, filter: "", selected: null, request: 0 };
		const detail = document.getElementById("detail");
		const empty = document.getElementById("detail-empty");
		const filterInput = document.getElementById("filter");
		const status = document.getElementById("status");
		const policyFilter = document.getElementById("policy-filter");
		const headers = Array.from(document.querySelectorAll("#witness-table th[data-sort]"));

		fetch("witnesses/index.json", { cache: "no-store" })
			.then((response) => {
				if (!response.ok) throw new Error(`index.json: HTTP ${response.status}`);
				return response.json();
			})
			.then((manifest) => {
				state.manifest = manifest;
				state.entries = manifest.witnesses || [];
				renderTable();
			})
			.catch((error) => {
				status.textContent = `Could not load witnesses/index.json (${error.message}). Run add_witness.py first.`;
			});

		headers.forEach((header) => {
			header.addEventListener("click", () => {
				const key = header.dataset.sort;
				state.sort = { key, dir: state.sort.key === key ? -state.sort.dir : 1 };
				renderTable();
			});
		});
		filterInput.addEventListener("input", () => {
			state.filter = filterInput.value.toLowerCase();
			renderTable();
		});
		policyFilter.addEventListener("change", renderTable);

		function renderTable() {
			if (!state.manifest) return;
			const rows = state.entries
				.filter((entry) => !state.filter || JSON.stringify(entry).toLowerCase().includes(state.filter))
				.filter((entry) => policyFilter.value !== "passed"
					|| entry.iso_ok === entry.iso_total && entry.eq_ok === entry.eq_total)
				.sort((a, b) => {
					const left = deckLabels(a.deckstyle)[state.sort.key] ?? a[state.sort.key];
					const right = deckLabels(b.deckstyle)[state.sort.key] ?? b[state.sort.key];
					if (typeof left === "number" && typeof right === "number") return (left - right) * state.sort.dir;
					return String(left).localeCompare(String(right)) * state.sort.dir;
				});
			status.textContent = `${rows.length} of ${state.entries.length} witnesses shown; each replays ${state.manifest.total_cards} cards across ${state.manifest.messages.length} messages`;
			headers.forEach((header) => {
				const selected = header.dataset.sort === state.sort.key;
				header.classList.toggle("sorted", selected);
				header.setAttribute("aria-sort", selected ? (state.sort.dir === 1 ? "ascending" : "descending") : "none");
			});
			tableBody.replaceChildren();
			rows.forEach((entry) => {
				const row = document.createElement("tr");
				if (state.selected === entry.file) row.classList.add("selected");
				const cells = [
					displayName(entry), entry.sha256.slice(0, 8), deckLabels(entry.deckstyle).initial_decks,
					deckLabels(entry.deckstyle).row_order, entry.symbols,
					`${entry.iso_ok}/${entry.iso_total}`,
					`${entry.eq_ok}/${entry.eq_total}`,
					entry.policy, entry.added,
				];
				cells.forEach((value, index) => {
					const cell = document.createElement("td");
					if (index === 0) {
						const button = document.createElement("button");
						button.type = "button";
						button.className = "witness-select";
						button.textContent = value;
						button.title = entry.name;
						button.setAttribute("aria-label", `Inspect ${entry.name}`);
						cell.appendChild(button);
					} else cell.textContent = value;
					if (index === 1) cell.title = entry.sha256;
					row.appendChild(cell);
				});
				row.addEventListener("click", () => {
					state.selected = entry.file;
					renderTable();
					const selectedButton = tableBody.querySelector("tr.selected button");
					if (selectedButton) selectedButton.focus({ preventScroll: true });
					loadWitness(entry);
				});
				tableBody.appendChild(row);
			});
			if (!rows.length) {
				const row = document.createElement("tr"), cell = document.createElement("td");
				cell.colSpan = 9;
				cell.textContent = "No witnesses match these filters.";
				row.appendChild(cell);
				tableBody.appendChild(row);
			}
		}

		function loadWitness(entry) {
			const request = ++state.request;
			empty.hidden = false;
			empty.textContent = `Loading ${entry.name}…`;
			detail.hidden = true;
			fetch(`witnesses/${entry.file}`, { cache: "no-store" })
				.then((response) => {
					if (!response.ok) throw new Error(`HTTP ${response.status}`);
					return response.json();
				})
				.then((document_) => {
					if (request !== state.request) return;
					showWitness(entry, document_);
				})
				.catch((error) => {
					if (request !== state.request) return;
					detail.hidden = true;
					empty.hidden = false;
					empty.textContent = `Could not load ${entry.file}: ${error.message}`;
				});
		}

		function chip(text, className) {
			const span = document.createElement("span");
			span.className = `chip ${className || ""}`.trim();
			span.textContent = text;
			return span;
		}

		function showWitness(entry, witness) {
			const decoded = decodeWitness(witness);
			const patterns = checkPatterns(witness.isomorphs || [], decoded.plaintexts);
			const patternsPassed = patterns.filter((check) => check.satisfied).length;
			const savedOk = matchesSavedPlaintext(witness, decoded.plaintexts);
			const replayOk = savedOk && decoded.failures.length === 0 && decoded.decoded === decoded.total;
			const groups = witness.equality_groups || [];
			const groupSatisfied = checkGroups(groups, decoded.plaintexts);
			const isoPlan = planIsomorphs(patterns);
			const groupPlan = planGroups(witness.equality_groups || []);
			const state_ = { mode: "isomorphs", hidden: new Set(), selectedHighlight: null, witness, decoded, isoPlan, groupPlan };
			detail.hidden = false;
			empty.hidden = true;

			const summary = document.getElementById("detail-summary");
			summary.replaceChildren(
				chip(displayName(entry), "name"),
				chip(`${deckLabels(witness.deckstyle).row_order} operation rows`, "deck"),
				chip(`Alphabet size: ${witness.alphabet_size}`, "symbols"),
				chip(`policy ${witness.audit ? witness.audit.policy : witness.policy.name}`, "policy"),
				chip(`Pattern checks: ${patternsPassed}/${patterns.length}`, patternsPassed === patterns.length ? "ok" : "bad"),
				chip(`PT equality groups: ${groupSatisfied.filter(Boolean).length}/${groups.length}`, groupSatisfied.every(Boolean) ? "ok" : "bad"),
				chip(`Replay: ${decoded.decoded}/${decoded.total}${savedOk ? "" : " (saved PT mismatch!)"}${decoded.failures.length ? " (replay failed!)" : ""}`, replayOk ? "ok" : "bad"),
				chip(`sha ${witness.audit.sha256.slice(0, 12)}…`, "sha"),
			);
			summary.firstChild.title = witness.name;
			const download = document.createElement("a");
			download.href = `witnesses/${entry.file}`;
			download.textContent = "Download witness JSON";
			download.download = entry.file;
			summary.appendChild(download);
			const exemptCells = new Set();
			patterns.forEach((check) => Object.entries(check.skips || {}).forEach(([instance, offsets]) => {
				const [name, start] = instance.split("@");
				offsets.forEach((offset) => exemptCells.add(`${name}:${Number(start) + offset}`));
			}));
			document.getElementById("policy-note").textContent =
				`Counts are under the selected policy${exemptCells.size ? `; exempt pattern positions: ${[...exemptCells].join(", ")}` : ""}. `
				+ `${groups.length} PT equality groups link ${groups.reduce((sum, group) => sum + group.length, 0)} positions `
				+ `(${groups.reduce((sum, group) => sum + Math.max(0, group.length - 1), 0)} independent equality constraints). `
				+ "Pattern and group counts overlap; they are not additive and do not score other hypotheses. Colors on CT mark corresponding positions, not equal CT values. Indices are zero-based.";

			const toolbar = document.getElementById("detail-toolbar");
			toolbar.replaceChildren();
			[["isomorphs", "Pattern checks"], ["groups", "PT equality groups"], ["none", "None"]]
				.forEach(([mode, label]) => {
					const button = document.createElement("button");
					button.type = "button";
					button.textContent = label;
					button.classList.toggle("active", mode === state_.mode);
					button.setAttribute("aria-pressed", String(mode === state_.mode));
					button.addEventListener("click", () => {
						state_.mode = mode;
						state_.selectedHighlight = null;
						toolbar.querySelectorAll("button").forEach((item) => {
							item.classList.toggle("active", item === button);
							item.setAttribute("aria-pressed", String(item === button));
						});
						applyHighlights();
						renderLegend();
					});
					toolbar.appendChild(button);
				});
			const spacer = document.createElement("span");
			spacer.className = "spacer";
			toolbar.appendChild(spacer);
			NAMES.forEach((name) => {
				const label = document.createElement("label");
				label.className = "message-toggle";
				const box = document.createElement("input");
				box.type = "checkbox";
				box.dataset.message = name;
				box.checked = true;
				box.addEventListener("change", () => {
					if (box.checked) state_.hidden.delete(name); else state_.hidden.add(name);
					document.querySelectorAll(`.message-line[data-message="${name}"]`).forEach((line) => {
						line.hidden = state_.hidden.has(name);
					});
					applyHighlights();
				});
				label.append(box, name);
				toolbar.appendChild(label);
			});

			const blocks = {
				ct: document.getElementById("ct-block"),
				pt: document.getElementById("pt-block"),
			};
			const refs = { ct: {}, pt: {} };
			["ct", "pt"].forEach((kind) => {
				const grid = blocks[kind].querySelector(".grid");
				grid.replaceChildren();
				const ruler = document.createElement("div");
				ruler.className = "ruler";
				for (let column = 0; column < Math.max(...NAMES.map((name) => MESSAGES[name].length)); column++) {
					const tick = document.createElement("div");
					tick.className = "tick";
					tick.textContent = column % 10 === 0 ? column : "";
					ruler.appendChild(tick);
				}
				grid.appendChild(ruler);
				NAMES.forEach((name) => {
					const line = document.createElement("div");
					line.className = "message-line";
					line.dataset.message = name;
					line.hidden = state_.hidden.has(name);
					const label = document.createElement("div");
					label.className = "message-label";
					label.textContent = name;
					const cells = document.createElement("div");
					cells.className = "cells";
					const source = kind === "ct" ? MESSAGES[name] : decoded.plaintexts[name];
					refs[kind][name] = [];
					source.forEach((symbol, column) => {
						const cell = document.createElement("div");
						cell.className = "cell";
						cell.dataset.message = name;
						cell.dataset.column = column;
						cell.textContent = symbol;
						cell.title = `${name}:${column} — ${kind.toUpperCase()} ${symbol}`;
						cell.addEventListener("mouseenter", () => highlightCrosshair(name, column));
						cell.addEventListener("mouseleave", () => highlightCrosshair(null, null));
						cells.appendChild(cell);
						refs[kind][name].push(cell);
					});
					line.append(label, cells);
					grid.appendChild(line);
				});
			});

			function highlightCrosshair(name, column) {
				document.querySelectorAll(".cell.crosshair").forEach((cell) => cell.classList.remove("crosshair"));
				if (name === null) return;
				document.querySelectorAll(`.cell[data-message="${name}"][data-column="${column}"]`)
					.forEach((cell) => cell.classList.add("crosshair"));
			}

			function applyHighlights() {
				["ct", "pt"].forEach((kind) => {
					NAMES.forEach((name) => {
						refs[kind][name].forEach((cell, column) => {
							cell.style.backgroundColor = "";
							cell.classList.remove("skipped", "failed", "selected-highlight");
							cell.title = `${name}:${column} — ${kind.toUpperCase()} ${cell.textContent}`;
						});
					});
				});
				if (state_.mode === "none") return;
				const plan = state_.mode === "isomorphs" ? state_.isoPlan : state_.groupPlan;
				const satisfied = state_.mode === "isomorphs"
					? patterns.map((check) => check.satisfied)
					: groupSatisfied;
				["ct", "pt"].forEach((kind) => {
					NAMES.forEach((name) => {
						const message = NAME_INDEX[name];
						plan.claimed[message].forEach((defaultClaim, column) => {
							let claim = defaultClaim;
							const selected = state_.selectedHighlight;
							const selectedCovers = selected !== null && (state_.mode === "isomorphs"
								? state_.isoPlan.covers[message][column].includes(selected)
								: groups[selected].some(([n, t]) => n === name && t === column));
							if (selectedCovers) {
								const check = patterns[selected];
								claim = { pattern: selected, skipped: state_.mode === "isomorphs" && check.instances.some(([n, start]) =>
									n === name && (check.skips?.[`${n}@${start}`] || []).includes(column - start)) };
							}
							if (!claim || state_.hidden.has(name)) return;
							const cell = refs[kind][name][column];
							if (!cell) return;
							cell.style.backgroundColor = state_.mode === "isomorphs"
								? colorFor(claim.pattern, satisfied[claim.pattern])
								: satisfied[claim.pattern] ? GROUP_COLOR(claim.pattern) : FAILED_COLOR;
							cell.classList.toggle("skipped", claim.skipped);
							cell.classList.toggle("failed", !satisfied[claim.pattern]);
							cell.classList.toggle("selected-highlight", selectedCovers);
							cell.title = `${name}:${column} — ${kind.toUpperCase()} ${cell.textContent}`
								+ (state_.mode === "isomorphs"
									? ` | pattern ${patterns[claim.pattern].key}`
										+ (claim.skipped ? " (exempt column)" : "")
									: ` | PT equality group ${claim.pattern + 1}`)
								+ (satisfied[claim.pattern] ? " (passed)" : " (failed)");
						});
					});
				});
			}

			const legend = document.getElementById("legend");
			function renderLegend() {
				legend.replaceChildren();
				const heading = document.getElementById("legend-heading");
				heading.hidden = state_.mode === "none";
				legend.hidden = state_.mode === "none";
				if (state_.mode === "none") return;
				const patternsMode = state_.mode === "isomorphs";
				heading.textContent = `${patternsMode ? "Pattern checks" : "PT equality groups"} (select an entry to highlight it and jump)`;
				const entries = patternsMode ? patterns : groups;
				entries.forEach((check, index) => {
					const passed = patternsMode ? check.satisfied : groupSatisfied[index];
					const item = document.createElement("button");
					item.type = "button";
					item.className = `legend-item ${passed ? "" : "failed"}`.trim();
					item.setAttribute("aria-pressed", "false");
					const swatch = document.createElement("span");
					swatch.className = "swatch";
					swatch.style.backgroundColor = patternsMode ? colorFor(index, passed) : passed ? GROUP_COLOR(index) : FAILED_COLOR;
					const text = document.createElement("span");
					text.className = "legend-text";
					const title = document.createElement("span");
					title.className = "legend-title";
					title.textContent = patternsMode
						? `${check.key} — ${passed ? "passed" : `failed columns ${check.failed_columns.join(", ")}`}`
							+ ` (${check.satisfied_columns}/${check.columns} pattern columns, ${check.instances.length} occurrences)`
						: `Group ${index + 1} — ${passed ? "passed" : "failed"} (${check.length} PT positions)`;
					const pattern = document.createElement("code");
					pattern.textContent = patternsMode ? check.pattern : check.map(([name, column]) => `${name}:${column}`).join(" = ");
					text.append(title, document.createElement("br"), pattern);
					item.append(swatch, text);
					item.addEventListener("click", () => {
						state_.selectedHighlight = state_.selectedHighlight === index ? null : index;
						Array.from(legend.children).forEach((element, i) => {
							element.classList.toggle("active", i === state_.selectedHighlight);
							element.setAttribute("aria-pressed", String(i === state_.selectedHighlight));
						});
						const occurrences = patternsMode ? check.instances : check;
						const first = occurrences.find(([name]) => !state_.hidden.has(name)) || occurrences[0];
						if (first && state_.selectedHighlight !== null) {
							const [name, column] = first;
							if (state_.hidden.delete(name)) {
								toolbar.querySelector(`input[data-message="${name}"]`).checked = true;
								document.querySelectorAll(`.message-line[data-message="${name}"]`).forEach((line) => { line.hidden = false; });
							}
							const cell = refs.ct[name]?.[column];
							if (cell) {
								cell.scrollIntoView({ block: "nearest", inline: "center", behavior: "smooth" });
								cell.classList.add("flash");
								setTimeout(() => cell.classList.remove("flash"), 1200);
							}
						}
						applyHighlights();
					});
					legend.appendChild(item);
				});
			}

			applyHighlights();
			renderLegend();
			Object.values(blocks).forEach((block) => { block.querySelector(".grid").scrollLeft = 0; });
			detail.scrollIntoView({ block: "start", behavior: "smooth" });
		}

		// linked horizontal scrolling between the two blocks
		let syncing = false;
		["ct", "pt"].forEach((kind) => {
			const element = document.querySelector(`#${kind}-block .grid`);
			if (!element) return;
			element.addEventListener("scroll", () => {
				if (syncing) return;
				syncing = true;
				const other = document.querySelector(`#${kind === "ct" ? "pt" : "ct"}-block .grid`);
				if (other && other.scrollLeft !== element.scrollLeft) other.scrollLeft = element.scrollLeft;
				syncing = false;
			});
		});
	}

	return { NAMES, MESSAGES, normalizeWitness, decodeWitness, matchesSavedPlaintext, planIsomorphs, planGroups, init };
});

if (typeof document !== "undefined") {
	window.addEventListener("DOMContentLoaded", () => globalThis.WitnessRepo.init());
}
