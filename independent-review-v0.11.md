# Independent review of draft v0.11 (the merge)

Scope: `leanvm_pq_soundness_theoremA_v0.11.md` (sha256 `7e1310c8…c3d1ae`, committed at `ce4786a`) and `theoremA_bounds_v0.11.py` (sha256 `f2f6c97f…0930c4`), against `leanvm_pq_soundness_theoremA_v0.10.md`, `theoremC_II_recursion_section8.2.md`, `theoremC_I_recursion_section8.3.md`, `l17-report.md`, and the Lean branch `pq-bridge-v11` (worktree `work/leanVM-pq-bridge-v11`, head `491356cc15`). Line numbers are those of the v0.11 file unless a file is named. Date: 2026-12-31.

**Verdict.** No Critical finding. One Major (a proof change inside §8.3 that the "reviewed" label does not cover, and that the change list omits). Eight Minor findings. Every number in the new text reproduces. Part 0 hashes matched before the commit.

---

## 1. Faithfulness of the merge

`diff v0.10 v0.11` gives 31 hunks, and nothing else changed. v0.10's file, `theoremA_bounds_v0.10.py` and the other v0.10 files are untouched (`git status` clean after the commit). The driver `theoremA_bounds_v0.11.py` holds no formulas of its own: it loads the v0.10, C_II, C_I and `params_v04` modules and asserts the `bc52cb9742` rows (checked by reading it: only `a_ks`, `a_i_direct`, `a_ii`, `c_ii` wrappers and `log2(n_nodes)`).

**Listed changes (all present, all as described):** §0 and §1 (the re-pin, lines 15 to 32, 176 to 204); §3 (prefix) (368 to 371); §6.2 direct form (435 to 436); §6.6 numbers (788 to 792); §6.8 (808 to 816); §7.9 numbers and last bullet (1178 to 1197); §8.1 to §8.3; §9 to §11; the scripts.

**§8.2 against `theoremC_II_recursion_section8.2.md`.** Differences: the "To insert" line (now 1239, with the pin note); the `55333f2b` pin tag updated to "unchanged at `982946bf6b`" (1242, 1259); one added bullet with the `982946bf6b` numbers (1336, values match the script: flips 2^-72.36, commutation 2^-93.08); the Model I bullet now points to §8.3 (1349); the source's "Changes elsewhere in the draft" block is dropped (it was an instruction to the merger, and each item is done). Nothing else.

**§8.3 against `theoremC_I_recursion_section8.3.md`.** Same housekeeping differences (1354, one added `982946bf6b` bullet at 1460, the "Changes elsewhere" block dropped, "§4 of the handoff" becomes "§7.9" at 1492). In addition **four substantive edits to the section's text**:
1. (prefix) bullet rewritten: now "$\hat x_i$ ranges over prefixes of histories on which the verifier returns", proved in Lean, "H3 alone does not give it" (1374; also 1361).
2. Escape relation restricted: "The relation ranges over inputs $\hat x$ that are prefixes of a history on which the verifier returns, so (prefix) applies to each of them. Restricting it only shrinks each escape set." (1387).
3. Step 2 gains a sentence: "The accepted proof's run returns, so its inputs are in the relation's range." (1406).
4. The "[I] side points" bullet is rewritten for the Lean status (1488).

Edits 1, 2 and 3 change the hypotheses and the proof of the section whose heading, TL;DR and §9 row say "reviewed 2026-12-30, fixes folded in" (1352, 23, 1503). They come from `l17-report.md` §5, not from `independent-review-8.3.md`, which never saw them.

**Changes not listed in "v0.11 changes" (section 1, lines 206 to 215):**
- 532: a note appended to §6.4 ("These are `ca09ce81`'s numbers").
- 1229 to 1235: §8.1's body is new text beyond "Theorem C at fan-out 32": the `LIMITATIONS.md` "Recursion composes" point, the "No depth counter at `982946bf6b`" bullet, the L12 statement-level bullet.
- 1381: the sentence "for Everbit ($\sigma \ge 320$) it is smaller" is new (not in the source section). See m3.
- 1387, 1406, 1374, 1488: the four edits above.
- 1513 to 1516, 1524, 1529 to 1530, 1562: §9 and §10 bullets rewritten (these fall under "§9 to §11: table rows…" only loosely).

### Findings

**M1 (Major). A proof change in §8.3 sits under a "reviewed" label and is not in the change list.** Lines 1352, 1387, 1406, 1374 (and 23, 1503 for the label). The restriction of the escape relation to returning prefixes is the only thing that makes (prefix) usable (the Lean proof covers returning histories only), so it is part of the proof, not a wording change. My own check of it is in section 2 below: it holds. But the label says the review covered it, and the review file does not.
*Fix:* add one line to "v0.11 changes" ("§8.3: escape relation restricted to prefixes of returning histories, with Step 2's matching sentence; added after the 2026-12-30 review, checked in `independent-review-v0.11.md` §2"), and in the §8.3 heading and the §9 row say "reviewed 2026-12-30; the returning-prefix restriction (v0.11) checked 2026-12-31". Optionally have the §8.3 reviewer read the three edited lines.

**m1 (Minor). "a property of $\hat x_i$ alone" (1374) is slightly too strong.** "The verifier returns on a history" is a property of the history relative to `leanVmVerifierProgram bytecode pd` (`PQBridge.lean:1761`, 1776), so it also depends on the bytecode and `pd`. In leanVM both are fixed by the statement and the IV. If the parse reads the bytecode length from the IV's extraction (§6.5 (j), already an [I] point at 1401), the range of the relation can change when `D_VC`'s IV extraction changes. That is inside the IV-class count the text already charges, so no number moves.
*Fix:* "(a property of $\hat x_i$, the bytecode and the public-input digest, fixed within a $D_{VC}$-block like the parse)".

**m2 (Minor). What Lean proves versus what §3 (368 to 371) and §8.3 (1374) say.** Lean (`group_stream_prefix`, `PQBridge.lean:1761`) says: for two returning histories whose first `skSizes.length = 2 + tables.length` *events* agree, `histStream (hist.take n) = (histStream hist).take L` with the same `L` on both, for every event index `n`. The draft says "$L$ a function of the announced sizes and $j$". Two links are not in the theorem: (a) group $j$ ↔ event index $n_j$ (that group starts sit at skeleton-fixed event indices comes from `same_sizes_same_skeleton`, `:729`, not from this lemma); (b) $\hat x_i$ at a group start is `histStream (hist.take n_i)`, an event boundary, whereas the §8.3 range says "prefixes of histories". A mid-event cut is not a group start, so nothing is lost, but the text should say "at group starts".
*Fix:* in §3, add "at group starts (event boundaries); the index $n_j$ of group $j$'s start is fixed by the skeleton (`same_sizes_same_skeleton`) [I]".

**m3 (Minor). New Everbit sentence at 1381 is unsourced and wrong at Everbit's own crossing.** "for Everbit ($\sigma \ge 320$) it is smaller" compares $t^3/2^\sigma$ at different $t$. At Everbit's crossing $t = 2^{90}$ it is $2^{-50}$ for $\sigma = 320$ (and $2^{-242}$ for $\sigma = 512$); only at $t = 2^{60}$ is it smaller than $2^{-76}$. The theorem does not carry the term, so the Everbit line at 1462 to 1469 is provisional in exactly this respect.
*Fix:* "for Everbit it is $2^{-50}$ ($\sigma = 320$) or $2^{-242}$ ($\sigma = 512$) at its crossing $t = 2^{90}$; the theorem does not carry it, so the $\sigma = 320$ row needs it added".

**m4 (Minor). Unlisted changes.** The list is under "Faithfulness" above (532, 1229 to 1235, 1381, 1517 to 1562). None changes a number.
*Fix:* add them to section 1's list, one line each.

**m5 (Minor). `theoremA_bounds_v0.11.py` is not the source of every figure the new text quotes.** Line 7 says v0.11's figures come from the driver. Three groups come from `theoremC_I_bounds.py` and `theoremC_II_bounds.py` directly: the Everbit rows (1462 to 1469: 90.34, 89.34, 86.84, 85.84, 84.84), the depth-8 and depth-9 losses (1455: $NV_T = 2^{49.7}$, 0.001 and 0.02 bits), and the fan-out 16 depth 4 to 6 columns. They reproduce (below), but only from those scripts.
*Fix:* in the "Numbers" paragraph (line 7), add "Everbit rows and depths above 3: `theoremC_I_bounds.py`, Sections 6 and the depth tables".

**m6 (Minor). Stale text, not marked as belonging to an older pin.**
- 621 and 734 (§6.5 (j) and its summary): "$k_c = 6$ … 6 at `stack_log` 28 to 30" as a fact of the verifier. At `982946bf6b` it is 7 (8 with the IV). §6.5 has no pin marker. `l17-report.md` §8 asks for exactly this update.
- 1077 to 1079 (§7.8, "At main"): "$m_{\max} = 34$", "The true longest zero-rate run at main is 33", "Theorem A_II at main is in §7.9". "main" now means `982946bf6b`, where $m_{\max} = 33$ and the zero-rate run is 32 (`l17-report.md` §1; §1's table, line 191). The text cites script v0.10 and `Q2II_MAIN`, so it means `bc52cb9742`.
- 1517 ("Context", PR #760): "The proved STARK figure sits about one bit below leanXMSS's" (leanXMSS about 59 bits). False at both `main` pins: 59.84 and 60.84 are above 59 by 0.8 and 1.8 bits. It was true at 58.3. This is the most visible of the stale lines: it sits in §9, which the text itself calls "what a leanVM issue could say".
- 1539 (§11 heading "refreshed after the `ca09ce81` report") and 1560 ("L10 … $k_c = 6$"): task records at the older pin; harmless once the heading names the pin.
- 5, 1502: "unless a line says 'at main'": ambiguous now that `main` moved; say "`bc52cb9742`".
- 835, 1557 vs 1541 to 1548: **two things called L9**. The task L9 (simulation theorem `Compile.run` → `runHist`, still open) and the new Lean "section L9" of `PQBridge.lean` (prefix, done). A reader of §6.8 line 835 ("the link … (L9) is still open") and §11 line 1543 ("(prefix) for returning histories in Lean") will conflate them.
*Fix:* mark each with the pin ("at `bc52cb9742`"), update 1517 to "about one bit above leanXMSS's at 59.84, 1.8 bits above at 60.84", and call the new section "PQBridge §L9-prefix".
No sentence still says "OP4 open", "fan-out 16" as current, or "[I: not written out]" as a current status (1367 says it in the past tense; 1231 labels fan-out 16 as earlier).

**m7 (Minor). Wording in the pin table (line 177).** "The commits that can move a parameter are #1237, #1239, #1280, #756 and #1223" omits #1182, which `l17-report.md` §0's table says moved Lean's `verifierQueries` (12767 to 12770) on the way; and #756 and #1223 move no number in the table (guest and recursion facts). Harmless, since the endpoint 13787 is right.
*Fix:* "the commits that matter".

**m8 (Minor, informational). $k$ at stack_log 27.** v0.10 says 608 measured (lines 39, 163); v0.11 says 592 (line 186 and `l17-report.md` §2). Different pin, probably the bus (#1237, #1239) removed groups, but no line says so. The static bound 850 is unaffected.
*Fix:* one clause: "(608 at `bc52cb9742`; the bus reduced the group count)" if that is the cause, or "not traced" [I].

---

## 2. (prefix): `group_stream_prefix` against §3 and §8.3

I read `PQBridge.lean:1681-1785` at head `491356cc15`. A text search finds no `sorry` or `admit`. I did not rebuild (8 GB machine); `l17-report.md` §3's build and axiom check is the evidence for that.

**What Lean proves.** `stream_prefix_of_sizes` (`:1739`): two histories on which the verifier returns and whose first `skSizes.length` events agree absorb the same number of scalars in their first `n` events, for every `n`. `group_stream_prefix` (`:1761`): the stream of `hist.take n` is `(histStream hist).take L` and the stream of `hist'.take n` is `(histStream hist').take L`, one `L`. `PrefixPartialTarget` (`:1776`) is a `def … : Prop` with no proof, as `l17-report.md` says.

**Does this give what §3 (368 to 371) and §8.3 (1374) state? Yes, with the two wording gaps in m2.**
- For $j < i$ and group-start prefixes of returning histories with the same announced sizes, $\hat x_j$ is the first $L_j$ scalars of $\hat x_i$, and $L_j$ is the same on every such history. So the map $\hat x_i \mapsto \hat x_j$ is a function. That is (prefix).
- The sizes are the first eight *events*, each a one-scalar read (`skSizes = replicate (2 + tables.length) Op.read`, `SkelDecode.lean:1363`), so "the first eight scalars of $\hat x_i$" (§3) is the same data. Any group start comes after them, so $\hat x_i$ contains them.
- The identification of `histStream` with $\mathsf{enc}$ goes through `stream_from_blocks` (`:559`), not one theorem. §3 says so and marks it [I]. Correct.
- "H3 (`group_start_along`) alone does not give it": agreed (`l17-report.md` §5; `stream_unique`, `:584`, and `group_start_along`, `:1094`, are about one group's block, not the cut position).
- `:559`, `:729`, `:1761`, `:1776` are the right lines.

**Does restricting §8.3's escape relation to prefixes of returning histories keep Lemma F_I and Step 2 valid? Yes.**
- **Range is closed under prefixes.** A prefix of a prefix of a returning history is a prefix of it. So (prefix) applies to every $\hat x_j$ read off an in-range $\hat x$, and the escape relation is well defined on its range.
- **(T), density (1396).** The relation only loses pairs. For an in-range $\hat x$ the escape set $B(\hat x)$ is the same set as before, and `anyCert_bound` (`Statements.lean:532`) covers every reachable history, so density at most $\kappa^*$ holds. For an out-of-range $\hat x$, $B(\hat x) = \emptyset$.
- **(H), tuple count (1397).** The count is a union bound over live tuples $tic(\hat x)$, $\hat x \in D_i$; fewer in-range entries cannot raise it. The range predicate does not depend on $D_i$ or on other entries, so "relation partition" (CDHZ Def. 6.5) and the block-wise fixedness at 1389 survive: $P^{(1)}$ is still monotone (adding entries only adds escapes). The one dependence is the bytecode and `pd` (m1), inside the existing IV-class count.
- **Step 2 (1406).** The winning group's $\hat x_i$ is the verifier's replay query on the accepted proof. The verifier returns on an accepted proof, and $\hat x_i$ is a prefix of that run's stream, so it is in range. Its earlier inputs $\hat x_j$ are read off by (prefix). This is what the new sentence says, and it is right.
- **Nothing downstream needs out-of-range entries to escape.** Steps 3 and 4 and the tree game use only $P_i^{(1)}$'s upper bound.
So the §8.3 argument stands. The sentence "Restricting it only shrinks each escape set" is correct, and it is the whole argument.

## 3. Pin facts against `l17-report.md`

Checked line by line, sections 0, 1, 6.8, 8.1, 8.2, 8.3. All agree, except the points in m6, m7 and m8:
- Pin `982946bf6b`, 2026-12-29, `PROTOCOL_VERSION` 20, #1286, 55 commits (report §0). ✓
- Table (lines 184 to 200): $|E| = 2^{192}$; `anyCert_bound` `Sound/Statements.lean:532`; grinds 17 bits, one per tree, 4 or 5 measured; `MAX_STACKED_LOG` 32 (#1280); $k \le 850$ [I]; $q_V$ 13,787 (`Verifier/Cost.lean:956-959`); $k_c$ 7 and 8; $m_{\max}/L$ 33/32; $\ell_{\max} = 2^{36}$ [I]; public $r_m$ group 3 calls, $64L/|E|$; transfer cost $(Q + 13787\cdot 2^{30})^2/2^{508}$, $2^{-388}$ at $Q = 2^{60}$ (I recomputed: $(2^{60} + 2^{43.75})^2/2^{508} = 2^{-388.0}$). ✓
- Unchanged-structure list; measured counts (six runs, 16 to 2,048 signatures, stack_log 21 to 27, $k$ 430 to 592); recursion facts (`MAX_RECURSIONS = 32`, node budget 800,000 prover-only, `NodeStatement` without depth counter, `Spec/Guest/Node.lean:63-66`, `batch_sound_aux` bound $(Q+2^9)2^{-186} + (Q+2^9)^22^{-255}$); `PQBridge` 281 theorem constants; paths under `formal/Proofs/lean_vm/`; the `l15-report.md` slip $2^{-368}$ vs $2^{-388}$. ✓
- §6.8 (808 to 816): $k_c$ 7/8; 3-call group with $64L/|E|$; bus fingerprint 5 calls; `grindBits ≤ 64` at `Sound/Moves.lean:807`; IV 493,448 Keccak-f; shapes before roots `whir.rs:347-350`, `lib.rs:274-293`. ✓
- §8.1 (1233 to 1235): `NodeRelation`/`ChildrenProven` at `Security/GuestSoundness.lean:112-123`; `LIMITATIONS.md` quote; no depth counter. ✓
- README and `LIMITATIONS.md` quotes. ✓

## 4. Numbers

`python3 theoremA_bounds_v0.11.py`: **exit 0, assertions pass** ("bc52cb9742 rows reproduce v0.10 and sections 8.2 / 8.3: asserted"). I also ran `theoremC_I_bounds.py` and `theoremC_II_bounds.py` (exit 0), because some quoted figures come only from them (m5). I extracted every `2^{…}` and two-decimal number from the new or changed regions (lines 15 to 32, 176 to 215, 368 to 371, 435 to 436, 532, 788 to 792, 808 to 816, 1178 to 1197, 1218 to 1235, 1237 to 1504, 1506 to 1548) and looked each up in the three outputs.

**Every number reproduces.** In particular, at `982946bf6b`, $C = 80$, $t = 2^{58}$ (the script's table; the text rounds to two decimals):

| Quantity | Text | Script |
|---|---|---|
| Thm. 11.3 crossing ($\le 1$ / $\le 1/2$) | 59.84 / 59.34 | 59.84 / 59.34 |
| A_I direct, A_II, Q2-II alone | 60.84 | 60.84 (60.34) |
| $C = 24$ | 60.71, 61.71 | 60.71, 61.71 |
| Theorem C, fan-out 32, $d = 1, 2, 3$ | 57.32, 54.82, 52.32 | 57.32, 54.82, 52.32 |
| Theorem C with A_I direct, $d = 3$ | 53.32 | 60.84 − 7.52 = 53.32 (`c1.txt`: 53.32) |
| C_II and C_I, $d \le 8$, $b = 32$ | 60.84 | 60.84 |
| Thm. 11.3 terms: online, guessing, commutation | $2^{-70.51}$, $2^{-122.27}$, $2^{-162.18}$ | same |
| A_II: Merkle flips, commutation | $2^{-72.36}$, $2^{-123.18}$ | same |
| C_II, $d = 3$: flips, commutation | $2^{-72.36}$, $2^{-93.08}$ | same |
| C_I: flips, commutation (1 proof / depth 3), guessing | $2^{-62.62}$; $2^{-123.18}$ / $2^{-93.08}$; $2^{-124.27}$ / $2^{-109.22}$ | same |
| `bc52cb9742` terms (online, guessing, commutation) | $2^{-70.68}$, $2^{-122.36}$, $2^{-162.40}$ | same |
| §7.9 table row for `982946bf6b` | 60.84, 61.71, 60.34, 59.84 | same |
| Everbit, $\sigma \in \{320, 512\}$ | 90.34 for all $N$; 89.34, 84.84 (union) | 90.34; 89.34, 86.84, 85.84, 84.84 |
| Union cost of fan-out 32 | 2.5, 5.0, 7.5 bits | $\tfrac12\log_2 N_d$ = 2.52, 5.02, 7.52 |
| Depth 8 and 9 losses | 0.001, 0.02 bits ($NV_T = 2^{49.7}$) | recomputed: $\log_2(1 + 2^{49.69 - 60.84}) = 0.0007$; depth 9 0.021 |
| Zhandry collision at $t = 2^{60}$, $\sigma = 256$ | about $2^{-76}$ | $2^{180 - 256}$ |
| Transfer term at $Q = 2^{60}$ | $2^{-388}$ | recomputed $2^{-388.0}$ |
| TL;DR gaps | 3.2, 2.8, 4.2 bits | 64 − 60.84 = 3.16; 63.65 − 60.84 = 2.81; 64 − 59.84 = 4.16 |

Numbers that did not reproduce: **none.** Old-pin numbers (`ca09ce81`: 58.34, 59.34; fan-out 16: 57.80, 55.79, 53.79; 56.30, 54.29, 52.29) are history and are marked as such; 56.30 comes from the v0.4 script, which I did not rerun. The "$2^{-65.03}$" at 1487 is the pre-review Merkle-flip figure that M1 of the 8.3 review changed; also history.

## 5. Stale text

See m6 (and m7, m8). No sentence says $k_c = 6$, 12,767, fan-out 16, "OP4 open", or "not written out" as a *current* fact at `982946bf6b` outside the items in m6. Lines 39, 70 to 81, 247, 163, 172 to 175, 530, 784, 789, 818 to 835 and 1560 say them for an older pin, and each sits in a block or sentence that names that pin (the "Earlier versions' summaries" heading at 34, the `ca09ce81` and `bc52cb9742` columns, "The rest of this section is v0.10's text, at `bc52cb9742`" at 816, or an explicit number-and-pin pair). Exceptions are in m6: 621, 734, 1077 to 1079, 1517.

## Summary

| Grade | Count | IDs |
|---|---|---|
| Critical | 0 | |
| Major | 1 | M1 |
| Minor | 8 | m1 to m8 |

---

## Fixes checked

Checked 2026-12-31 against the committed draft (`f071142`, sha256 `b981d81e…f7e8`; line numbers are that file's). `python3 theoremA_bounds_v0.11.py`: exit 0, assertions pass; no number in the draft changed (the diff touches text only).

- **M1: done.** Listed at 213 (with the review pointer), label added at the §8.3 heading (1357), the two §9 rows (1506, 1513) and the TL;DR review bullet (23). The restriction itself now says "group-start prefixes" (1392).
- **m1: done.** 1379: "a property of $\hat x_i$, the bytecode and the public-input digest", with the IV-class flip charge pointing to §6.5 (j).
- **m2: done.** 374 (§3) now states what Lean proves (same announced sizes, same $L$, every event index $n$), that group starts are event boundaries, and that the link from group $j$ to its event index is [I] via `same_sizes_same_skeleton` (`:729`). 1379 and 1392 say "group-start".
- **m3: done.** 1386 gives $2^{-50}$ ($\sigma = 320$) and $2^{-242}$ ($\sigma = 512$) at $t = 2^{90}$ and says the provisional instance must add it at $\sigma = 320$. The Everbit rows (1467 to 1474) are not recomputed with the term; the text says it does not move the crossing. I did not verify that claim.
- **m4: done.** 213 to 218 list §8.3's proof edit, §8.1, the Everbit sentence, the pin labels in §6.4, §6.5, §7.8 and §11, and the §9 to §11 rewrites. The review line is at 218.
- **m5: done.** 9 names the Everbit rows, the depth 8 and 9 losses and the fan-out 16 columns beyond depth 3 as coming from `theoremC_I_bounds.py` and `theoremC_II_bounds.py` run directly. (The line says "run directly" and does not give section numbers; fine.)
- **m6: mostly done.**
  - Done: 626 and 739 (§6.5 $k_c$, 7 at the pin); 1082 to 1084 (§7.8 now "At `bc52cb9742`", 33 vs 32, A_II at both pins); 1522 (leanXMSS comparison corrected); 5 ("in v0.10, `main` meant `bc52cb9742`"); 840 ("task L9", still open at the pin); 202 (the Lean section "headed L9 there, but not task L9"); 1565 ($k_c$ at both pins).
  - Partly done: 1544 (§11 heading) only gained "v0.11 items first"; it still says "refreshed after the `ca09ce81` report". Harmless, since each item names its pin.
  - Not changed, and not needed: 1507 ("L9 is formalization only") sits in the `ca09ce81` row.
- **m7: done.** 177: "The commits that matter", with #1182 added and the 12,767 to 12,770 to 13,787 path.
- **m8: done.** 185: "608 at `bc52cb9742` came from a different signature count, and the difference is not traced". That is an [I]-style statement; I did not check that the earlier run used a different count. The first part ("different signature count") contradicts my guess that the bus caused it; I cannot confirm either from `l17-report.md`, which says only that the same shapes now give a larger `stack_log`.

**Not fully addressed:** the §11 heading (m6, cosmetic); the Everbit instance not recomputed with the collision term (m3, the text says so); m8's explanation of 608 versus 592 is an unverified claim.
