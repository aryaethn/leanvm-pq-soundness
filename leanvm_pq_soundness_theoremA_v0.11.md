# Post-quantum soundness of leanVM's Fiat-Shamir compilation: Theorem A, v0.11

*Working draft, 2026-12-31. v0.11 re-pins the draft to leanVM `main` at `982946bf6b` (2026-12-29, `PROTOCOL_VERSION` 20), from the code agent's `l17-report.md` (§1, "Pin (v0.11)"), and adds two sections on recursion: §8.2 (Theorem C_II, Model II) and §8.3 (Theorem C_I, Model I, with a direct Theorem A_I as its one-proof case). Both were reviewed by independent agents. No headline number moves at the new pin. v0.10's file stays in the repository unchanged, because the public posts link to it.*

*v0.10 (2026-12-15) re-pinned the headline to leanVM `main` at `bc52cb9742`, from the code agent's `l15-report.md` (§1, "Pin"). The derivations in §3 to §8 are unchanged in form; where they quote numbers, those are for `ca09ce81` unless a line says "at main" (in v0.10, `main` meant `bc52cb9742`). v0.9 proves Q2 in Model II, one random function with forward quantum access (§7.8, Theorem Q2-II), adds the sharper commutator constant from VCVio as a provisional number (§6.7), and records the CDHZ authors' answers (§2.3). Amended the same day with the code agent's `l13-report.md` (seed against Keccak-256 layout): §2.1, §7.3, §7.8, §10 and §11. Third amendment (2026-12-15): the Lean check of Lemma D (hypothesis (shape) added to Theorem Q2-II) and leanVM's change of parameters on `main` (§1, "Pin"). v0.8 folds in the code agent's `l10-report.md` (tree shapes at `ca09ce81`): O4 step (j) is now verified, and $k_c = 6$. v0.7 closes task Rd6: CDHZ Sections 8.3, 9 and 11.4 re-derived step by step for one shared Merkle oracle (§6.5, O4). v0.6 adds the machine-checked O5 (`pq-bridge-report-2.md`: Lean L6, L7 and L8 on branch `scratch/pq-bridge`). v0.5 folded in the Lean bridge (`pq-bridge-report.md`, branch `scratch/pq-bridge`) and corrects the O5 mapping (§6.3). v0.4 added proofs of the bridging obligations O1 to O4 (§6.5), the transcription of CDHZ Thm. 11.3 (§6.6, task Rd1) and the recursion answer from CDHZ (§8, task Rd2), from the paper's text (CDHZ, version of March 2, 2026). Everything else is as in v0.3, which was v0.2 with every code fact confirmed at leanVM `ca09ce81`, using the code agent's `report.md` (cited below as "report", with its section names A1 to A7, B and D1 to D13). v0.2 itself merged and replaced:*
- *v0.1 (2026-11-11, leanVM commit `64f80302`, Lean pin `40f877dc`);*
- *the v0 skeleton (2026-12-08, commit `ca09ce81`).*

*Numbers: v0.11's figures come from `theoremA_bounds_v0.11.py`, which holds no formulas of its own. It imports, unedited, `theoremA_bounds_v0.10.py` (Theorem A_I through Thm. 11.3, Theorem Q2-II, Theorem A_II, the Grover ceiling), `theoremC_II_bounds.py` (§8.2), `theoremC_I_bounds.py` (§8.3) and `params_v04.py` (the parameters at `982946bf6b`, from `l17-report.md`). It prints the figures at `bc52cb9742` and at `982946bf6b`, and asserts that the `bc52cb9742` rows reproduce v0.10. The Everbit rows (§8.3), the losses at depths 8 and 9, and the fan-out 16 columns beyond depth 3 come from `theoremC_I_bounds.py` and `theoremC_II_bounds.py` run directly. Older sections cite `theoremA_bounds_v0.10.py` by section number, for the pin they name. Exact parameters: `params_v02.py` (`ca09ce81`), `params_v03.py` (`bc52cb9742`), `params_v04.py` (`982946bf6b`). The toy checks in `collapse_toy_check.py` are unchanged from v0.1.*

---

## 0. TL;DR

- **Headline at leanVM `main` (`982946bf6b`, 2026-12-29), the same as at `bc52cb9742`** [V: script v0.11]:
  - **59.84 bits** through CDHZ's Thm. 11.3 (Theorem A_I, Model I): the bound stays $\le 1$ up to $t = 2^{59.84}$ ($\le 1/2$ up to $2^{59.34}$). This is the figure that does not rest on a direct argument.
  - **60.84 bits** by the direct proofs: Theorem A_I, direct (§8.3, Model I) and Theorem A_II (§7.9, the two-oracle model of Lean's `soundnessErrorAS`). Both are on paper and reviewed by independent agents, with no human reader yet.
  - With the commutator constant 24 (provisional, §6.7): 60.71 and 61.71. The Grover ceiling is $2^{63.65}$.
- **New in v0.11 (1): recursion without a loss in depth** (§8.2, §8.3).
  - Running the hybrids once for the whole aggregation tree keeps a single Fiat-Shamir term. With 32 children per node (`MAX_RECURSIONS = 32`), Theorem C_II (Model II) and Theorem C_I (Model I) stay at **60.84 bits at every depth up to 8**.
  - The union bound of §8.1 (Theorem C) gives 57.32, 54.82 and 52.32 bits at depths 1, 2 and 3.
  - Hypotheses, as for Theorem C: H_rel (the AROM gap) and (depth), a bound on the number of nodes. leanVM's node statement has no depth counter, and its own `formal/LIMITATIONS.md` lists "Recursion composes" as an assumption [V: L17].
  - Reviews: §8.2, no Critical or Major finding (2026-12-19); §8.3, no Critical and one Major, fixed with no number moving (2026-12-30). The v0.11 merge then restricted §8.3's escape relation to prefixes of histories on which the verifier returns (Lean proves (prefix) only there); the review of the merge checked that step (2026-12-31).
- **New in v0.11 (2): a direct Theorem A_I** (§8.3, one proof). Thm. 11.3's coefficient 4 becomes $(1+2^{-40})$, which gives 60.84 bits in Model I. The proof holds the other rounds' oracles fixed, as CDHZ's Lemma 6.7 does, and needs one more fact about the encoding, (prefix) (§3). Lean proves (prefix) for leanVM on the histories the proof uses [V: `group_stream_prefix`, branch `pq-bridge-v11`].
- **New in v0.11 (3): re-pinned to `982946bf6b`** (task L17, `l17-report.md`; §1, §6.8).
  - **What changed:** a $2^{32}$-word stack (#1280), so up to 7 Merkle trees (8 with the IV) and Lean's $q_V \le 13{,}787$; the bus replaced the table constraints (#1237, #1239), with every front group still at most $2^{-128}$; static $m_{\max} = 33$; the guest is written in Lean (#756); the node budget is 800,000, checked by the prover only; `/formal` was reorganized (#1006).
  - **What did not change:** $|E| = 2^{192}$, `SECURITY_BITS = 128`, the single 17-bit grind before each WHIR query message, the seed and the duplex, `anyCert_bound` at $2^{-128}$, hypothesis (shape), the route through `keccak256_transfer2`, and `MAX_RECURSIONS = 32`.
  - **O1 to O5 still hold** (§6.8). `PQBridge` is rebased as branch `pq-bridge-v11`, and builds with no `sorry` and standard axioms only.
- **leanVM's own claims at the pin** [V]: the README still says "128-bit ROM (64-bit QROM) soundness"; `formal/LIMITATIONS.md` says "Classical adversaries only, no quantum security". The best proved figure on our route, 60.84 bits, is 3.2 bits below the README's 64 and 2.8 bits below the Grover ceiling; through Thm. 11.3 (59.84) it is 4.2 bits below the README's.

**Earlier versions' summaries** (kept as history; their numbers are for the pin each one names):

- **New in v0.10 (2): Theorem A_II is proved on paper** (§7.9). Q2-II is composed with the Merkle part directly, with one partition over both databases, because CDHZ's Thm. 11.3 cannot be used as a black box. At `main` it gives **60.84 bits** ($\le 1$ up to $t = 2^{60.84}$; 61.71 with the constant 24): its leading term is $(1+2^{-40})\,80\,t^2\,2^{-128}$, the standalone Q2-II term, where CDHZ's route pays a factor 4. It holds in the model Lean's own classical bound `soundnessErrorAS` uses: a random oracle for Keccak-256 and a random function on states. An independent agent reviewed §7.8 and §7.9 (2026-12-16): no Critical finding, one Major (Keccak-256 queries after the extractor), fixed by one more hybrid. What is left for a statement about the deployed permutation is the transfer from the permutation to that model (Q-transfer), or Q1 with Q2-P.
- **New in v0.10 (1): O1 to O5 hold at `main`** (§6.8, task L16). Every Lean fact they use is present on `pq-bridge-main`, and $\Pi_1$ loses its nonce.
- **New in v0.10: the headline is re-pinned to leanVM `main`** (`bc52cb9742`, after PR #1160; from `l15-report.md`) [V: script v0.10, Sections 1f and 5c].
  - **Theorem A_I at main: $\le 1$ up to $t = 2^{59.84}$** ($\le 1/2$ up to $2^{59.34}$). With the constant 24 (provisional) it is $2^{60.71}$. The Grover ceiling is $2^{63.65}$. Recursion at depths 1, 2 and 3: 57.80, 55.79 and 53.79 bits.
  - **Why it moved.** Every group is now held to $2^{-128}$ after its grind (`anyCert_bound`), instead of $2^{-125}$. The only grind left is 17 bits before each WHIR query message, and Lean's 64-bit grind cap is never reached. The field is 192 bits, so $r_{\min} = 192$.
  - **What did not change** [V]: the seed, the duplex discipline (`AdmissibleVm`), nonzero-rate group starts (L7), hypothesis (shape), and Lean's route through `keccak256_transfer2`. Our `PQBridge` was rebased onto main and builds with no `sorry` (branch `pq-bridge-main`).
  - **Counts at main:** $k \le 800$ (608 measured at stack_log 27), Lean's $q_V \le 12{,}767$, $k_c = 6$ (7 with the IV), $m_{\max} = 34$, longest zero-rate run 33 (the script takes $L = 2^{13}$, §7.8). They enter only terms below $2^{-56}$ at $t = 2^{60}$.
  - **Model II at main:** Theorem Q2-II stays $\le 1$ up to $2^{60.84}$; its lower-order terms are $2^{-114.4}$ at $t = 2^{58}$. Theorem A_II (§7.9) also gives 60.84 bits.
  - **leanVM's own claims** [V]: the README says "128-bit ROM (64-bit QROM) soundness", which is half the ROM figure, as "62-bit QROM" was at `ca09ce81`. `formal/LIMITATIONS.md` says "Classical adversaries only, no quantum security". The best proved figure on our route is 4.2 bits below the README's.
- **New in v0.9: Q2 is proved in Model II, one random function (§7.8, Theorem Q2-II)** [proved here on paper; its classical lemmas are machine-checked, the quantum assembly is not].
  - **Model II.** The transcript duplex runs over one uniformly random function on $\{0,1\}^{1600}$ with quantum forward access, and Keccak-256 is a separate oracle. It sits between Model I (one prefix oracle per history) and the QRPM. It is the model of Lean's `q2_duplex_state_restoration_qrom_target`.
  - **Result.** The state-restoration error is $C(T_g+1)T_g\,\varepsilon^*$ plus terms below $2^{-114}$ at $t = 2^{58}$, where $T_g = t + V_g$ and $V_g$ counts the verifier's nonzero-rate calls. Chain lengths do not enter the leading term. $C = 80$ is CDHZ's constant.
  - **The idea.** Squeeze links and zero absorb blocks are exactly the calls with zero rate. Hold that half of the function fixed, as CDHZ's Lemma 6.7 holds the other rounds' oracles fixed, and compress only the other half. Then each group's outputs are a function of one compressed value, the output at its start. No partial chain ever sits in the compressed database, so the obstacle of §7.6 disappears. The price is a concentration term, $2^{-114.4}$ at $t = 2^{58}$.
  - **What remains:**
    - composition with CDHZ Thm. 11.3 (**Q2-comp**; done on paper in v0.10, §7.9);
    - the permutation case (**Q2-P**), where the split fails.
  - **Versus the Lean target:** the leading term has $t + V_g$ where the target has $t + k$, and there is one extra square-root term. Suggested target changes are in §7.8.
- **Provisional: 59.21 bits with the sharper commutator constant (§6.7).**
  - VCVio proves CDHZ's Cor. 5.6 with constant 24 instead of 80, and the 80 in Thms. 6.9 and 6.10 enters only through Cor. 5.6.
  - The leading term would drop from $320t^2 2^{-125}$ to $96t^2 2^{-125}$: 59.21 bits, 3.44 bits below the Grover ceiling, with recursion at 57.16, 55.16 and 53.16 bits for depths 1 to 3.
  - The headline stays 58.34 until the authors confirm the substitution.
- **CDHZ points settled** (private communication, 2026-12-14, §2.3): the shared-oracle factor $k_c$ (O4) and grinding as salt (Lemma G) are as in this draft, and the $\kappa_{\text{online}}$ typo is in Thms. 8.3 and 8.4. No number changes.
- **L13 is in (`l13-report.md`, amendment).**
  - **Model II is the model of leanVM's own Lean proof** [V: `Common/Keccak.lean:20-24`, `LeanVMRpm.lean:29-40`]. Lean's classical transfer `keccak256_transfer2` moves the random-permutation event to "a random oracle $H$ and a random function $F$ on states", at a cost of $q^2/2^{508}$, and the main bound `soundnessErrorAS` lives there. So Theorem A_II would be the quantum counterpart of that bound, and the rest of the QRPM gap is a quantum version of the transfer (§7.8).
  - **The seed input is a legal first Keccak-256 block** [V]: a 256 B Merkle leaf at level 1 or deeper, $\mathrm{IV} \| \mathrm{PI} \| 0^{72} \| T$, has the seed input as its first permutation input. A 512 B level-0 leaf can replay three transcript calls if `lanes = 64` (reachability not decided). Final, padded Keccak-256 calls never coincide with transcript calls, up to a capacity collision.
  - **No attack:** the prover could compute those outputs anyway. It only shows that the transcript and Keccak-256 are not independent oracles in the real scheme. Lean handles this classically with a duplex discipline; nothing quantum exists yet.
- **Second amendment (same day).**
  - **Theorem Q2-II has no open steps left.** Zhandry's Lemma 5 and the union step in Combes's proof were checked against the papers, and the Cor. 5.8 step against CDHZ p. 34. The knowledge form, Theorem Q2-II-K, is written out.
  - **Q2-comp does not follow as a black box** (§7.9). CDHZ's BCS proof answers each Fiat-Shamir query from the commitments in that query's input (Lemma 11.10, Construction 11.9, step 2c), and a duplex query does not contain them. The proposed route is a direct proof with one partition over both databases. Its commutator step (Lemma E) is proved, and three items remain.
- **Third amendment: two findings from the agents.**
  - **Lean check of Q2-II: the classical half is complete.** Lemmas A, B, C (mean and concentration) and D, and the bridge to the protocol's escape bound, are machine-checked with no `sorry` (draft PR #1547, standard axioms). Left: the quantum assembly, which is PR #1509's own open target `q2_duplex_state_restoration_target`. **Claim 2 was false as written**: it needs hypothesis (shape), that a group's number of extra blocks does not depend on the move. leanVM meets it by L10 [I]. Theorem Q2-II now assumes it (§7.8).
  - **leanVM `main` moved** (§1, "Pin"). PR #1160 (2026-12-13) switched to a 192-bit field and plain WHIR, and set the per-group target to $2^{-128}$, with grind credit capped at 64 bits. The README now says "128-bit ROM (64-bit QROM)". Everything in this draft is pinned to `ca09ce81`. With $\varepsilon^* = 2^{-128}$ and the other parameters held, Theorem A_I gives **59.84 bits** (60.71 with constant 24); the Grover ceiling is 63.65. The README's 64 bits is above both. Re-pinning is task L15.
- **Headline in v0.10, at leanVM `main` (`bc52cb9742`; unchanged at `982946bf6b`): 59.84 bits by CDHZ's Thm. 11.3 (Theorem A_I, Model I), and 60.84 by the direct proof (Theorem A_II, Lean's two-oracle model; reviewed by an independent agent, not yet by a human reader). At `ca09ce81`: 58.34 and 59.34.**

- **New in v0.8: L10 is in, and Theorem A_I in Model I is proved.** All five bridging obligations O1 to O5 are done, and the bound is **58.34 bits** (knowledge soundness). Only L9 is left, and it is formalization only.
  - **Tree shapes [V: L10].** Every tree's depth and leaf size are functions of the eight announced scalars, the bytecode length and constants, and all of these are absorbed before the tree's root. The proof has no length fields. So O4 step (j) holds, and there is no protocol finding.
  - **The bytecode length enters the level-0 depth.** The bytecode is committed by the IV, not sent in the clear, so the extractor reads the depth from the IV's extraction. CDHZ's proofs already hold the other database fixed when one is queried, so the bounds do not move (§6.5 (j)).
  - **$k_c = 6$, not 5.** There is one tree per WHIR level, 3 to 6 per proof, with 6 at `stack_log` 28 to 30. There is no separate Keccak-batch tree in an execution proof; v0.7 misread report A6 on that. The online factor is $8/3$ (1.42 bits), and the online term is $2^{-70.68}$ at $t = 2^{58}$.
  - **Every number is unchanged.**
- **New in v0.7: O4 is proved line by line (task Rd6 done), and Theorem A_I in Model I is complete on paper.** The bound is still **58.34 bits** (knowledge soundness), and every number in this draft is unchanged.
  - **One constant changes, and v0.4 to v0.6 had it wrong.** With one hash oracle for all trees, $\kappa_{\text{online}}$ grows by $(k_c+2)/3$, where $k_c$ is the number of Merkle roots per proof (6 at most over all shapes, by L10 in v0.8; 546 unconditionally).
    - The reason: each Fiat-Shamir query records the whole tuple of earlier commitments. With separate oracles a tuple puts one root into each database; with a shared oracle it puts all $k_c$ roots into one. This is CDHZ's stated reason for separating the oracles ("for better bounds").
    - v0.4's step (c) counted commitments instead of tuples, so it claimed no change.
  - **What it costs:**
    - at $t = 2^{58}$ the online term goes from $2^{-72.1}$ to $2^{-70.7}$ ($k_c = 6$), or to $2^{-64.6}$ (unconditional $k_c = 546$);
    - the leading term is $2^{-0.68}$, so nothing moves.
  - **What does not change:** $\kappa_{\text{com}}$, $\kappa_{\text{extract}}$ and $\kappa_{\text{offline}}$. Every use of distinct indices in CDHZ's Sections 8.3, 9 and 11.4 is listed in §6.5 (a) to (j), with its replacement.
  - **One new code fact to confirm:** each tree's depth is fixed by data absorbed before its root. CDHZ fix tree lengths in advance; leanVM's depend on the shape. That was agent task L10 (confirmed in v0.8).
  - **What remained:** L10 (a code check, done in v0.8) and L9 (formalization only).
- **New in v0.6: O5 is machine-checked.** On branch `scratch/pq-bridge`, `PQBridge.lean` now has 97 theorems, with no `sorry` and only the standard axioms.
  - It defines the §6.3 knowledge state function `KState` in Lean.
  - It proves CDHZ's three clauses: prover moves keep the state at 0 (`kstate_prover_move`); a group moves it from 0 to 1 with probability at most the certificate's $\varepsilon(h)$ (`kstate_group`); and accepting without a good candidate is an escape (`accept_not_doomed_of_not_good`).
  - The first-commitment doom no longer needs a decomposition hypothesis (`D_at_first_commit'`).
  - Group starts carry a nonzero tag, against a Lean model of the sponge run (`group_start_along`).
- **Theorem A_I in Model I was then complete**, apart from two items:
  - **Rd6:** a paper-level re-derivation of O4's inspected steps (done in v0.7).
  - **L9 (formalization only):** linking the Lean sponge model to the real `Compile.run` by one simulation theorem. The link already holds clause by clause.
- **The bound is 58.34 bits** (knowledge soundness, at the measured parameters).
- **New in v0.5: the Lean side of O5 is in, and the O5 mapping is corrected.**
  - **What your agent proved** (52 theorems, no `sorry`, standard axioms only):
    - prover moves keep doom;
    - group escapes are bounded;
    - acceptance at the end is controlled by the candidates;
    - merged groups are single groups;
    - O2's three layout facts hold.
  - **Its key finding.** The certificate's doom holds at the first commitment *always*. So v0.1 to v0.4's mapping, "doomed iff the extractor fails", was wrong; it would have charged honest runs to escapes.
  - **The fix.** The new knowledge state function splits on whether the first commitment has a valid candidate (§6.3). With it, O5 is proved from the Lean lemmas.
  - **What is left for Theorem A_I in Model I:**
    - two small Lean lemmas, L6 and L7;
    - an optional Lean capstone, L8;
    - the line-by-line re-derivation of O4's inspected steps, Rd6.
  - **The bound is unchanged at 58.34 bits.** `anyCert_bound` gives $2^{-125}$ for every history.
- **New in v0.4: Theorem A_I is complete apart from the Lean side.** All four paper obligations are now written out.
  - **O1, O2 and O3 are proved.** O3 needs no new argument: leanVM's IV is exactly CDHZ's committed-instance mechanism, with the bytecode as the implicit instance, committed by a one-leaf Merkle tree on its own length class of Keccak-256 inputs.
  - **O4 is proved in its quantitative part.** The one lemma that changes when trees share a hash oracle (online instability) keeps the same $3t/2^\sigma$ bound. *(Corrected in v0.7: it grows by $(k_c+2)/3$; see above.)* The rest of CDHZ's Sections 9 and 11.4 was checked by inspection; a line-by-line re-derivation is open as task Rd6.
  - **What remains:** O5, the Lean side your agent is running (L2 to L4).
- **The knowledge-soundness form** (CDHZ Thm. 11.3, transcribed) gives **the same 58.34 bits**. Its Merkle and statement-binding terms are $2^{-69.7}$ or smaller at $t = 2^{58}$.
- **Recursion, answered from CDHZ.** CDHZ's extractability definition lets the adversary use the extractor, so a union bound over nodes is legitimate. That gives 56.3 bits at depth 1, 54.3 at depth 2 and 52.3 at depth 3. The Fiat-Shamir bad event is global in CDHZ's proof, but the Merkle extraction terms are not, so a depth-free bound would need new work.
- **New in v0.3.** The parameters are confirmed at `ca09ce81`, and the bit count is unchanged at 58.34. What the measurements change:
  - $\varepsilon^* = 2^{-125}$ *exactly*, and it is attained by the bus fingerprint group.
  - "Group" must mean Lean's group: a maximal run of challenge calls. This is because 10 to 12 protocol messages per proof start with an all-zero rate block.
  - Q2 now matters more:
    - the longest group is 38 calls (45 at the worst allowed shape);
    - every proof has 39 to 47 groups of more than one call;
    - the group that attains $\varepsilon^*$ is itself a 17-call group.
- **What is proved today (modulo routine obligations).** Theorem A_I is a soundness theorem against quantum adversaries in Model I, where Keccak-256 and the transcript are two independent random oracles with quantum access.
  - The bound is $320(t+k+1)(t+k)\cdot 2^{-125}$ plus negligible terms. It stays $\le 1/2$ up to $t = 2^{57.84}$ and $\le 1$ up to $2^{58.34}$: **about 58.3 bits.**
  - v0.1 gave 59.84 because the per-group target was then $2^{-128}$. The code's target is now $2^{-125}$.
- **Correction to the v0 skeleton: its direct QRPM proof does not work as written.**
  - The Carolan-Majenz sparsity lemma (CM26) only covers *increasing* properties of an *unordered* database.
  - Merkle soundness depends on order: was a preimage queried before or after its root was absorbed? An unordered database cannot record that.
  - So the skeleton's Lemma A.2, its 61.0-bit figure, and its depth-free recursion claim are **withdrawn**.
- **Theorem A_P (QRPM) is reduced to two named open lemmas.**
  - **Q1:** on-the-fly extraction with a two-sided compressed permutation oracle. This is the permutation analogue of the extraction machinery Chiesa, Di, Hu and Zheng (CDHZ) built for random oracles.
  - **Q2:** groups drawn over several permutation calls.
  - Everything leanVM-specific beneath them is proved here as **Lemma K**: classical flip probabilities over one shared permutation, including the classical multi-call case. It reproduces the shape of the EF's classical bound.
- **If Q1 and Q2 hold with CDHZ's constants,** Theorem A_P gives the same 58.3 bits. The terms that only exist for a shared permutation are about $2^{-335}$ at $t = 2^{58}$.
- **Attack ceiling:** Grover reaches success 1/2 at $2^{62.15}$ queries, so the proved statement sits 4.3 bits below the attack.
- **Simplification:** working with one database for the whole adversary removes v0.1's obligations O1, O3 and O4, and the skeleton's domain-separation lemma. This only takes effect once Q1 exists.
- **Recursion:** what is safe today is a union bound over nodes. It costs $\tfrac12\log_2 N_d$ bits, which is 4.05 bits at depth 2.

---

## 1. What changed

| Item | v0.1 (Nov 11) | v0 skeleton (Dec 8) | v0.2 |
|---|---|---|---|
| Per-group target $\varepsilon^*$ | $2^{-128}$ | $2^{-125}$ | $2^{-125}$ [V: `SECURITY_BITS`, handoff] |
| Model I number | 59.84 bits | not computed | **58.34 bits** (script, Section 1) |
| Realization to the permutation | ACMT indifferentiability (v0.1 §8) | not used | **Blocked**: PR #760 reports ACMT Lemma 7.6 false. Kept in the script for reference only. |
| Direct QRPM proof | open problem OP1 | Lemmas A.1 to A.3, "about 61 bits" | Flawed step identified (§7.2). Replaced by Theorem A_P with open lemmas Q1 and Q2. |
| Multi-call groups | free in Model I (Lemma C1) | Lemma A.3, open | Classical case proved (K5). Quantum case is Q2, still open. |
| Recursion | not claimed | "depth-free" | Union bound today; the global version needs Q1 (§8) |

**Pin (third amendment).** This draft analyses leanVM at `ca09ce81` (2026-12-07), with some facts from `64f80302`. `main` has moved 80 commits since then [V: `git log`, work/leanVM, fetched 2026-12-15]:
- **PR #1160** (`c2ca69cbae`, 2026-12-13), "192-bit field, plain WHIR, 128-bit security":
  - Scalars have three 64-bit limbs plus a tag, in four lanes.
  - A challenge is read from the first four lanes of a permutation output, and the proof of work from the fourth lane of the permutation that absorbed the nonce [V: `formal/Statement/Verifier/Transcript.lean` at `main`].
- **The certificate's bound** (`anyCert_bound`, `formal/lean_vm/LeanVM/Protocol/EndToEnd/Sound/Statements.lean`): every escape bound, discounted by the proof of work before its group with credit capped at 64 bits, is at most $2^{-128}$ [V].
- **The README** says "128-bit ROM (64-bit QROM) soundness" [V].
- **Re-pinned (task L15, `l15-report.md`)** [V unless marked; the script's `LEANVM_MAIN` and `params_v03.py`]:

| | `ca09ce81` | main (`bc52cb9742`) |
|---|---|---|
| Field, $r_{\min}$ | $2^{128}$, 128 | $2^{192}$, 192 |
| Per-group target $\varepsilon^*$ after grind | $2^{-125}$ | $2^{-128}$ (`anyCert_bound`) |
| Grinds | 3 to 21 bits, many messages | 17 bits before each WHIR query message only |
| Challenge lanes / proof-of-work lane | 0 and 1 / 2 | 0 to 3 / 3 |
| Scalar layout in a duplex call | $[c_0, c_1, 0, \text{tag}]$ | $[c_0, c_1, c_2, \text{tag}]$ |
| Leaf sizes (level 0 / deeper) | 512 B / 256 B (4 / 2 calls) | 512 B / 384 B (4 / 3 calls) |
| $k$ (groups) | 546 (measured) | $\le 800$ [I: 608 measured at stack_log 27, about 700 by slope at 30] |
| Lean's $q_V$ | 13,708 | 12,767 |
| $k_c$ | 6 | 6, 7 with the IV |
| $m_{\max}$ / $L$ (static) | 45 / 44 | 34 / 33 |
| Theorem A_I, $\le 1$ at ($C = 80$) | $2^{58.34}$ | $2^{59.84}$ |
| same, $C = 24$ (provisional) | $2^{59.21}$ | $2^{60.71}$ |
| Grover ceiling ($1/2$) | $2^{62.15}$ | $2^{63.65}$ |
| README | "125-bit ROM (62-bit QROM)" | "128-bit ROM (64-bit QROM)" |

  - Unchanged structure [V]: seed layout, `AdmissibleVm`, nonzero-rate group starts, (shape) (with a static check of every read's count; not machine-checked), `keccak256_transfer2` (now $(Q + 12767\cdot 2^{30})^2/2^{508}$).
  - `PQBridge.lean` and `PQBridge/Run.lean` rebased onto main as branch `pq-bridge-main` of `aryaethn/leanVM`: 339 theorems, no `sorry`, standard axioms. `kstate_group` takes whatever `εmsg` is, so it now gives $2^{-128}$.
  - Not redone: the paper-level restatement of O1 to O5 against main's group list (task L16), and the WHIR numerators, which `params_v03.py` takes as Lean's bound $2^{-128}$ (task Py4).
  - The README's "64-bit QROM" is 4.2 bits above the proved figure and 0.35 bits above the Grover ceiling; it is half the ROM figure, a heuristic rather than a proved bound [I]. leanVM's own `formal/LIMITATIONS.md` says "Classical adversaries only, no quantum security" [V].

**Pin (v0.11, task L17, `l17-report.md`).** v0.11 analyses leanVM at `982946bf6b` (2026-12-29, "leanPCS at 67e63be", #1286; `PROTOCOL_VERSION = 20`), 55 commits after `bc52cb9742` [V: L17 §0]. The commits that matter are #1237 and #1239 (the bus), #1280 (the $2^{32}$ stack), #1182 (Lean's query bound, 12,767 to 12,770 on the way to 13,787), #756 (the guest in Lean) and #1223 (fan-out 32).

| | `bc52cb9742` (v0.10) | `982946bf6b` (v0.11) |
|---|---|---|
| Field, $r_{\min}$ | $2^{192}$, 192 | same |
| Per-group target after grind | $2^{-128}$ (`anyCert_bound`) | same (`Sound/Statements.lean:532`) |
| Grinds | 17 bits before each WHIR query message | same, one per tree (4 or 5 measured) |
| Largest stack (`MAX_STACKED_LOG`) | $2^{30}$ words | $2^{32}$ (#1280) |
| $k$ (groups) | $\le 800$ | $\le 850$ [I: 592 measured at stack_log 27, about +27 per step; 608 at `bc52cb9742` came from a different signature count, and the difference is not traced] |
| Lean's $q_V$ | 12,767 | 13,787 (`leanVmQueryBound_eq`, `Verifier/Cost.lean:956-959`) |
| $k_c$ (Merkle trees) | 6, 7 with the IV | 7, 8 with the IV |
| $m_{\max}$ / $L$ (static) | 34 / 33 | 33 / 32 |
| $\ell_{\max}$ (script) | $2^{34}$ | $2^{36}$ [I] |
| Public $r_m$ group | 9 calls, $9L/\lvert E\rvert$ | 3 calls, Lean numerator $64L/\lvert E\rvert$ |
| Theorem A_I, Thm. 11.3, $\le 1$ at ($C = 80$ / 24) | $2^{59.84}$ / $2^{60.71}$ | same |
| Theorems A_I direct and A_II ($C = 80$ / 24) | $2^{60.84}$ / $2^{61.71}$ | same |
| Theorem C, $d = 1, 2, 3$, fan-out 32 ($C = 80$) | 57.32 / 54.82 / 52.32 | same |
| Theorems C_II and C_I, $d \le 8$, fan-out 32 ($C = 80$) | $2^{60.84}$ | same |
| Transfer cost of `keccak256_transfer2` | $(Q + 12767\cdot 2^{30})^2/2^{508}$ | $(Q + 13787\cdot 2^{30})^2/2^{508}$, $2^{-388}$ at $Q = 2^{60}$ |
| README | "128-bit ROM (64-bit QROM)" | same |

  - **Unchanged structure** [V: L17 §1]: the seed, the duplex, 24-byte scalars, 192-bit challenges, the proof of work in lane 3, 64- and 48-word leaves, the IV (493,448 Keccak-f calls), hypothesis (shape) (static check of every read's count), the route through `keccak256_transfer2`.
  - **Numbers:** every crossing is unchanged to four decimals [V: script v0.11, and the agent's `repin_v11_check.py`]. The new counts enter only terms below $2^{-56}$ at $t = 2^{60}$.
  - **Measured counts** (L17 §2): six runs from 16 to 2,048 signatures, stack_log 21 to 27, $k$ from 430 to 592. 4,096 signatures could not be run on the agent's machine (memory), so $k$ at stack_log 32 is extrapolated [I].
  - **Recursion facts** [V: L17 §1]: `MAX_RECURSIONS = 32`; the node budget (800,000) is checked by the prover only; `NodeStatement` is $\langle$claims, deferredClaim$\rangle$, with no depth counter. The child-batching sub-transcript has groups of one call, with Lean bound $(Q+2^9)\,2^{-186} + (Q+2^9)^2\,2^{-255}$ (`batch_sound_aux`); it belongs to the aggregation-soundness hypothesis of §8.2 and §8.3.
  - **Lean** [V: L17 §3, §5]: `PQBridge` rebased as `pq-bridge-v11` (head `491356cc15`) with one mechanical fix; 281 theorem constants, no `sorry`, standard axioms only. A new section of `PQBridge.lean` (headed "L9" there, but not task L9 of §11) proves (prefix) for returning histories (`group_stream_prefix`).
  - **Paths:** Lean files moved from `formal/lean_vm/...` to `formal/Proofs/lean_vm/...` (#1006). Sections that cite older pins keep the old paths.
  - **A slip in `l15-report.md`:** its §6 gives the transfer term at $Q = 2^{60}$ as $2^{-368}$; it is $2^{-388}$ at both pins. This draft never quoted it.

**v0.11 changes:**
- **§0, §1:** re-pinned to `982946bf6b` (L17); headline unchanged.
- **§3:** hypothesis (prefix), with its Lean proof for returning histories.
- **§6.2 and §6.6:** the direct Theorem A_I (§8.3) beside the Thm. 11.3 form; §6.6's terms at both `main` pins.
- **§6.8:** O1 to O5 re-checked at `982946bf6b`.
- **§7.9:** numbers at `982946bf6b`; the last bullet now points to §8.3.
- **§8:** v0.10's §8 becomes §8.1 (Theorem C at fan-out 32); new §8.2 (Theorem C_II) and §8.3 (Theorem C_I and the direct Theorem A_I), with their reviews `independent-review-8.2.md` and `independent-review-8.3.md`.
- **§8.3, inside the proof:** the escape relation is restricted to group-start prefixes of histories on which the verifier returns, with the matching sentence in Step 2 and rewritten (prefix) and status bullets, because Lean proves (prefix) for returning histories only. Added after the 2026-12-30 review; checked in `independent-review-v0.11.md` §2 (M1).
- **§8.1:** new bullets on `LIMITATIONS.md`'s "Recursion composes", the missing depth counter at the pin, and the in-circuit verifier (L12 at the statement level).
- **§8.3, setting:** the digest-collision term at Everbit's crossing.
- **§6.4, §6.5, §7.8, §11:** pin labels on statements that hold for older pins only.
- **§9 to §11:** table rows; the "what a leanVM issue could say" bullets and the Context line rewritten; OP4 done on paper and the (prefix) item; tasks L17 (done), L12 (statement level), L18 and L19 (new, optional).
- **Review of the merge** (`independent-review-v0.11.md`, 2026-12-31): no Critical; M1 and m1 to m8 folded in. No number moved, and every number reproduced.
- **Scripts:** `theoremA_bounds_v0.11.py` (driver) and `params_v04.py`; `theoremA_bounds_v0.10.py` is unchanged.

**v0.10 changes:**
- **L16 (§6.8):** O1 to O5 re-checked at main.
- **Theorem A_II (§7.9):** the direct proof, replacing v0.9's "route proposed". Script Section 5d (`theorem_A_II_direct`).
- **Lean, sixth pass (draft PR #1547, head `0879a5c7`):** the last `sorry` removed; the classical half of Theorem Q2-II (Lemmas A to D and the bridge) is machine-checked. §7.8's status rewritten.
- **Lean, fifth pass (draft PR #1547, head `60ceac56`):** Lemma C's concentration half instantiated: orbit agreement, bounded differences on $\mathcal Y$, the density bridge and the conditional-mean step machine-checked; `lemmaC_concentration` stated exactly, with one `sorry` where `combes_union` is applied (elaborator timeout).
- **Lean, fourth pass (draft PR #1547, head `75a92da7`):** generic McDiarmid (by boxes, exact Hoeffding constant) and Combes's extension (`combes`, `combes_union`) machine-checked, 41 theorems in three files. Lemma C's concentration half is now only an instantiation; §7.8 gives the exact choice of $\epsilon$ that matches the stated constants.
- **Lean, third pass (draft PR #1547):** the bridge from the replay to `IsRBREscapeBounded`, and Lemma C's mean half; McDiarmid confirmed absent from Mathlib.
- **Lean, second pass (draft PR #1547):** Lemma B proved in full and Claim 3's prefix-level step formalized; §7.8's status paragraph updated.
- **Theorem A_II, independent review (2026-12-16):** no Critical; M1 (Keccak-256 queries after the extractor) fixed by the hop $G_2 \to G_2'$; m5's factor $(1+\delta)$ adopted, giving 60.84 bits at main; m1 to m12 folded into §7.8 and §7.9. Script: `theorem_A_II_direct` modes, `Q2II_MAIN` with $L = 2^{13}$, $M = 2^{40}$.
- **Theorem A_II, second pass:** the four [I] steps closed (hybrid swap, reductions, Merkle flip count, prefix consistency); the proof's own coefficient 2 stated, with 60.34 bits at main, while the headline keeps Thm. 11.3's 4. Script Section 5d prints both.
- **Re-pin to main (L15):** TL;DR, the "Pin" table above, §7.8's numbers at main, §9's table, and tasks L15 (done), L16 and Py4 (§11). Script v0.10: `Q2II_MAIN` and Section 5c.

**v0.9 changes:**
- **Third amendment:** hypothesis (shape) in Theorem Q2-II and Lemma D, with the Lean status of Lemmas A, B and D (§7.8); the "Pin" note on leanVM `main` (§1); script Section 1e; task L15 (§11).
- **Second amendment:** Theorem Q2-II's last [I] steps checked; Theorem Q2-II-K added; §7.9 (Q2-comp) added; §2.3 entries for Zhandry and Combes upgraded to [V].
- **Amendment (L13):** Model II identified as the endpoint of Lean's classical transfer (§7.8); the seed and Keccak-256 coincidence described exactly (§7.3); seed wording fixed (§2.1); L13 closed and L14 added (§11).
- **Theorem Q2-II (§7.8):** Q2 proved in Model II, with Lemmas A to D. Script Section 5.
- **§6.7:** the commutator constant 24 from VCVio, as a provisional number (script Section 1d). The script now takes the constant as a parameter of the Fiat-Shamir term only.
- **§2.3:** the CDHZ authors' answers on O4, grinding and the typo; CMSZ19's Thm. 17, Combes's inequality and Zhandry's Lemma 5 added.
- **§7.6:** Q2's status split into Model II (proved) and the QRPM (Q2-P, open).
- **§9 to §12:** table rows for Q2-II and A_II, open problems Q2-comp and Q2-P, agent task L13 (seed against Keccak-256 layout), references.

**v0.7 changes (task Rd6):**
- **O4:** proved step by step (§6.5, (a) to (j)), replacing "by inspection".
- **Correction:** the shared-oracle online error is $80(k_c+2)\,w\,t^2/2^\sigma$, not CDHZ's $240\,w\,t^2/2^\sigma$. v0.4's step (c) counted commitments where CDHZ's partition counts tuples.
- **Commutation:** $80(k_c+2t+2)/2^\sigma$, no larger than CDHZ's once $t+1 \ge k_c$.
- **Numbers:** all unchanged (script v0.7, Section 1c).
- **New [I]:** tree depths must be fixed by absorbed data. That is task L10.

**v0.8 changes (L10 report):**
- **(j) is verified.** Depths, leaf sizes and level-0 lanes depend only on the announced scalars, the bytecode length and constants, all absorbed before each root.
- **$k_c = 6$** (it was 5).
- **No separate Keccak-batch tree in execution proofs.**
- **The bytecode length is read from the IV's extraction.** The bounds are unchanged.

**v0.3 changes, all from report:**
- **$q_V$:** 13708 in Lean units, not 12006 (D3).
- **$k$:** 420 to 546 groups, not the estimate 4096 (D4).
- **Group length:** $m_{\max}$ is 38, or 45 at the worst shape, not about 23 (D2).
- **Leaves:** 256 and 512 bytes, not 384 and 512 (D5).
- **Slots:** $s \le 2$, with root halves in lanes 0, 1, 4 and 5 (D6).
- **Lean:** now in-tree at the same commit, with `anyCert_bound` at $2^{-125}$ (D7).
- **Grouping:** "group" now means Lean's group (D1, §5).
- **Spec gaps found:** D10 and D11 (§10).

---

## 2. Facts the draft stands on

### 2.1 Transcript at `ca09ce81` [V: report A1 to A6; spot-checked in the clone on 2026-12-08]

**Field and duplex.**
- Scalars live in $E = K[y]/(y^2+xy+1)$ with $K = \mathrm{GF}(2^{64})$, so $|E| = 2^{128}$. A scalar is written as $[c_0, c_1, 0, \mathsf{tag}]$ over four lanes.
- The duplex runs in overwrite mode: rate in lanes 0 to 15, capacity in lanes 16 to 24.
- Up to four scalars wait. A fifth one flushes the four waiting first.
- Tag 1 marks every prover scalar, roots included as two scalars. Tag 4 marks a grinding nonce. No other tag values exist.

**Seed.** Start from the all-zero state, write the IV in lanes 0 to 3 and the public input in lanes 4 to 7, and permute once. Lanes 8 to 24 of this first permutation input are zero, so the seed *input* has capacity zero; the state after the seed is the permutation's output, and its capacity is pseudo-random [V: L13 §1]. The IV is Keccak-256(`"leanvm-v1"` ‖ bytecode).

**Squeeze.**
- Every challenge is lanes 0 and 1 of its own permutation output.
- A squeeze with nothing waiting writes an all-zero rate.
- Lanes 2 to 24 are never read, except lane 2 for the proof of work.

**Grind.**
1. The nonce is absorbed, possibly sharing its block with up to three waiting scalars.
2. One permutation runs.
3. Its lane 2 must have $b$ low zero bits, and its lanes 0 and 1 become the next challenge.

A 0-bit grind sends and permutes nothing. In a multi-call group, the grind is always on the first call.

**Query indices.** Each 128-bit sample yields $\lfloor 128/\delta \rfloor$ exact $\delta$-bit indices, with no rejection or reduction.

**Merkle trees.**
- They use Ethereum Keccak-256 over the same permutation: rate 1088, capacity 512, padding `0x01`…`0x80`.
- A node is one Keccak-f call on the 64-byte pair.
- Leaves are 512 bytes at level 0 (4 calls) and 256 bytes at later levels (2 calls).
- No tree index, level or position tag enters any hash input.
- Openings are not absorbed.
- Each root takes scalar slots 0 and 1 of one block, so it sits in lanes 0, 1, 4 and 5.

**Per-proof counts** (report B; four proofs at `--log-inv-rate 1`):
- 420 to 546 Lean groups and 430 to 558 protocol messages.
- The longest group is 38 calls (level-0 queries plus $\lambda_1$), or 45 at the worst allowed shape.
- Each proof has 39 to 47 groups with $m > 1$. Among them: the OOD points ($m$ equals stack_log), the bus fingerprint (17 calls) and the ring map (17 calls).

**Verifier cost.**
- Measured: at most 5708 queries in Lean units (one Keccak-256 call counts as one query).
- In permutation calls: about 499,938, or $2^{18.93}$. Of these, 493,448 are the IV hash over the $2^{23}$-word bytecode.

**Error budget** (report A5):
- $\varepsilon^* = 2^{-125}$ exactly, attained by the bus fingerprint group (error $2^\mu/|E|$, ground by $\mu - 3$ bits).
- The worst WHIR message over all 60 allowed shapes is $2^{-125.000275}$.
- WHIR runs in the Johnson list-decoding regime. Lists are at most 166 at level 0, which is the knowledge extractor's candidate budget, and at most 274 deeper.

### 2.2 leanVM's classical proof in Lean [V: report A7; in-tree at `ca09ce81`]

- **Location.** The Lean development is vendored in-tree, at the same commit as the Rust (toolchain v4.36.0). The old separate pin `40f877dc` no longer applies.
- **`CertG` / `Cert`** (`Compile/Prog.lean:277-298`). Fields: `D`, `ε`, `read`, `grind`, `commit`, `group` and `final`. Groups start at a `Boundary` (`:237-243`): a history ending in a read, a grind or a commit.
- **`romSound`** (`Compile/Rom/Sound.lean:241`): $\Pr[\text{accept} \wedge \text{Doomed}] \le (Q_A+Q_V)(\varepsilon_{\max} + \mathit{failBound})$.
- **`anyCert_bound`** (`EndToEnd/Sound/Statements.lean:521`): bounds by $\varepsilon_{msg} = 2^{-125}$.
- **`leanVmQueryBound_eq`** (`Verifier/Cost.lean:1011`): 13708.
- **`doomed_of_not_extracted`** (`EndToEnd/Sound/Theorem.lean:692`).
- **Knowledge soundness** (`Protocol/LeanVMSound.lean`): two random oracles, and a straight-line deterministic extractor that list-decodes the first commitment at the Johnson threshold (at most 166 candidates).
- **`LeanVMRpm`** (`Protocol/LeanVMRpm.lean:37-40`): the transfer to the random-permutation model, at cost $(Q + 13708\cdot 2^{30})^2/2^{508}$.

### 2.3 Published results used

- **CDHZ**, ePrint 2025/2166 [V from the PDF, in v0.1]:
  - Defs. 3.3 to 3.6 (round-by-round soundness and relaxed knowledge soundness);
  - Def. 6.1 (post-quantum state restoration with salts);
  - Thm. 6.9: $\varepsilon_{sr} \le 80(t+k+1)(w+k)\varepsilon_{RBR} + (t+k+1)k/2^{r_{\min}}$;
  - Thm. 8.3 (Merkle multi-extractability, one oracle per tree);
  - Thm. A.1 (adaptive soundness) and Thm. 11.3 (straight-line knowledge soundness).
  - The paper does not discuss grinding.
- **The CDHZ authors' answers** [V: reply of 2026-12-14 to the 2026-12-09 email; private communication, to be cited publicly only once they agree]:
  - **Shared Merkle oracle.** Separate oracles were meant to save the factor $k_c$ in the online-extraction error; with one shared oracle they expect the extra factor $k_c$, as in O4.
  - **Grinding.** They see no obstacle to treating proof-of-work bits as salted randomness the verifier requires to be zero (Lemma G).
  - **Typo.** The argument order of $\kappa_{\text{online}}$ is wrong in Thms. 8.3 and 8.4, not in Thm. A.1. The script keeps the worse of the two readings, which only touches a $2^{-70}$ term.
  - **Constant.** VCVio formalizes their commutator bound with 24 in place of 80 (§6.7). Whether 24 carries into Thms. 6.9 and 6.10 was asked on 2026-12-14; no answer yet.
- **VCVio** `CommutatorSharp.lean` [V: read on VCVio `main`, 2026-12-14]: `l2_opNorm_commutator_purifiedMeasurement_sq_le_twentyFour_mul`, the purified-measurement bound of CDHZ Cor. 5.6 with constant 24.
- **VCVio PR #1509** at `cc9eba7` [V: read 2026-12-15]: Lean targets for O4's shape rule, the two-sided commutator slack, and Q2 over `qrpmSpec S` and over `qromSpec S S` (the latter is Model II, §7.8).
- **CMSZ19**, ePrint 2019/428, Thm. 17 [V: fetched 2026-12-15]: the sponge over a random function is quantum indifferentiable with $\varepsilon = 56q(q+1)/2^c + \sqrt{7q(q+1)^2/2^c}$, for an injective padding whose last bit is nonzero. The final version covers random functions only.
- **Combes**, arXiv 1511.05240, Thm. 2.1 and its proof [V: fetched 2026-12-15]: if $f$ has $c$-bounded differences on a set $\mathcal Y$ with $p = 1 - \Pr[X \in \mathcal Y]$, then $\Pr[f(X) - \mathbb E[f \mid \mathcal Y] \ge \epsilon] \le p + \exp(-2((\epsilon - p\bar c)^+)^2/\sum_i c_i^2)$ with $\bar c = \sum_i c_i$. The proof applies McDiarmid's inequality to the extension $\bar f(x) = \inf_{y \in \mathcal Y}\{f(y) + d_c(x,y)\}$, which equals $f$ on $\mathcal Y$ and satisfies $\mathbb E\bar f \le m + p\bar c$. The event $X \notin \mathcal Y$ enters only once, through a union bound.
- **Zhandry**, ePrint 2018/276, Lemma 5 [V: fetched 2026-12-15]: if an algorithm outputs $k$ pairs $(x_i, y_i)$ and $p$ is the probability that they satisfy a relation with $y_i = H(x_i)$, and $p_0$ is the probability of the same with $D(x_i) = y_i$ for the compressed database $D$ measured right after the output, then $\sqrt p \le \sqrt{p_0} + \sqrt{k/2^n}$. CDHZ's Lemma 6.8 is the case $k = 1$.
- **CM26**, Carolan and Majenz, arXiv 2609.28469 [V, Section 5 summary fetched 2026-12-08]:
  - The database is an injective partial function with no record of insertion order (Def. 3.4).
  - Inverse queries are supported (Thm. 4.2, Cor. 4.3).
  - The simulation error is $120q/\sqrt{N-q+1} + q(q+1)/(N-2q+1)$.
  - Sparsity $s_t$ (eq. 84) is a maximum over $h \notin B$ with $|h| \le t$ of the larger of the forward and inverse completion counts.
  - Lemma 5.2: $\sqrt{p_{db}} \le 2\sqrt2 \sum_{t<q} \sqrt{s_t/(N-t)}$, **for increasing $B$ only**.
  - Lemma 5.1: the adversary must output the witnessing pairs itself.
  - No online-extraction result. The paper has a commutator bound $\|[B, \mathsf{cpO}_x]\| \le 2\sqrt{2b/s}$ for projectors onto increasing properties.
- **Carolan**, ePrint 2025/1734 (also arXiv 2509.18586), and **Kim**, ePrint 2026/2135: earlier and concurrent compressed permutation oracles [V: abstracts].
- **ACMT**, ePrint 2025/731: sponge quantum indifferentiability. Its proof is blocked by the Lemma 7.6 issue in PR #760 [V: handoff].
- **Chiesa-Orrù**, ePrint 2025/536 (classical duplex Fiat-Shamir, post-quantum listed as open), **Feistel Tools**, ePrint 2026/146 (3-round soundness only), and **Bünz-Chen-Guan**, ePrint 2026/2326 (classical proof-of-work): context [V, in v0.1].

---

## 3. Setup (from v0.1; (prefix) added in v0.11)

**Grinding IOP.**
- A public-coin IOP with $k$ challenge groups. **A group is Lean's group:** a maximal run of challenge calls after a read, a grind or a commit (`Boundary`, `Compile/Prog.lean:237`). It is not a single protocol message; see §5 for why this matters.
- Before group $i$ the prover sends $m_i = (a_i, W_i)$: a plain part and an oracle part.
- Group $i$ is $r_i$ uniform bits $\rho_i$.
- The protocol has round-by-round errors $\varepsilon_i$ (CDHZ Def. 3.4), or knowledge errors $\kappa_i$ (Def. 3.6), and proof-of-work sizes $b_i \ge 0$.
- Write $\varepsilon^* := \max_i 2^{-b_i}\varepsilon_i$.

**Model I and the compiled argument.** There are two independent random oracles: $H$ (Merkle trees and the statement digest) and the transcript oracle $T$, called once per group.
- The group-$i$ output is $(\tau_i, \rho_i) := T(\mathsf{enc}(x, a_1, \mathsf{root}_1, \nu_1, \dots, a_i, \mathsf{root}_i, \nu_i))$, where $\nu_i$ is the nonce.
- The verifier rejects unless every $\tau_i = 0^{b_i}$, then runs the IOP verifier on the $\rho_i$, checking openings with $H$.
- $\mathsf{enc}$ must be injective and must determine $i$.
- **(prefix)** (new in v0.11, used only by §8.3): for $j < i$, group $j$'s input is a function of group $i$'s, for every group-$i$ input that is a prefix of a history on which the verifier returns.
  - For leanVM this is proved in Lean [V: `group_stream_prefix`, `PQBridge.lean:1761`, branch `pq-bridge-v11`; L17 §5]. Lean proves that two returning histories with the same announced sizes (their first events, each a one-scalar read) absorb the same number $L$ of scalars in their first $n$ events, for every event index $n$. Group inputs sit at group starts, which are event boundaries, and the event index of group $j$'s start is fixed by the skeleton (`same_sizes_same_skeleton`, `:729`) [I: this link is not one Lean statement]. So group $j$'s input is the first $L_j$ scalars of group $i$'s, with $L_j$ a function of the announced sizes and $j$.
  - H3 (`group_start_along`) alone does not give it; it gives Lemma C1's premise.
  - For histories that need not return it is a stated Lean target, `PrefixPartialTarget` (`:1776`), which §8.3 does not need. Lean's `histStream` is identified with $\mathsf{enc}$ through `stream_from_blocks` (`:559`), not by one theorem [I].

---

## 4. Lemma G (grinding) [proved here]

**Lemma G.** Let an IOP have RBR errors $(\varepsilon_i)$ with state function $\mathsf{State}$. Let IOP' have group randomness $(\tau_i, \rho_i)$ with $\tau_i$ uniform on $\{0,1\}^{b_i}$, and let its verifier reject unless all $\tau_i = 0$. Then IOP' has RBR errors $(2^{-b_i}\varepsilon_i)$. The same holds for relaxed RBR knowledge soundness, with the same extractor applied after removing the $\tau_i$.

*Proof.* Put $\mathsf{State}'(x, tr) = 0$ if some completed $\tau_j \ne 0$, and $\mathsf{State}(x, \mathsf{strip}(tr))$ otherwise. Check each clause:
- Empty transcript: unchanged.
- Prover moves: they keep the state.
- Full transcripts: $\mathsf{State}' = 1$ exactly when all $\tau_j = 0$ and $V$ accepts.
- A verifier move from state 0 reaches state 1 only if $\tau_i = 0$ and $\mathsf{State}(\mathsf{strip}(tr)\|\rho_i) = 1$. These are independent, so the probability is at most $2^{-b_i}\varepsilon_i$.

For knowledge soundness use $\mathsf{KState}' := [\text{all } \tau_j = 0] \wedge \mathsf{KState}(\mathsf{strip}(\cdot))$ and $E' := E \circ \mathsf{strip}$. ∎

Exact toy check: Check 3 of `collapse_toy_check.py`.

Lemma G shows that Fiat-Shamir with grinding is Fiat-Shamir of IOP' with the nonce in CDHZ's salt slot. Only the honest prover changes: it searches for a good nonce, which affects completeness and prover time only.

---

## 5. Lemma C1 (group collapse, Model I) [proved here]

**Lemma C1.** Let $g$ be a random function on nonempty block sequences, and set $T(\hat h) := (g(\hat h), g(\hat h\|0), g(\hat h\|0\|0), \dots)$. Restricted to sequences that end in a nonzero block, $T$ has independent outputs, and one query to a cell of $g$ is one query to a component of $T$.

*Proof.* Suppose $\hat h \ne \hat h'$ both end in a nonzero block and $\hat h\|0^a = \hat h'\|0^b$ with $a \ge b$. Then $\hat h' = \hat h\|0^{a-b}$, which ends in a nonzero block only if $a = b$. So the cell sets are disjoint. ∎ (Toy check: Check 2.)

**Application.** With Lean's grouping, every group-start history ends in a block that carries a scalar, hence a nonzero tag. The code agent asserted this on every run and found no exception (report B, R2). The later squeezes of a group write zero rate (§2.1). So a whole multi-call group, proof-of-work bits included, is one call to $T$ in Model I.

**Why per-message grouping does not work [V: report A5, B, D1].**
- With one group per protocol message, 10 to 12 messages per proof start with an all-zero rate block:
  - every bus GKR combiner after the first, which directly follows the previous layer's $y$;
  - the Keccak reduction's first message, which directly follows the public-input challenge $r_m$.
- Their histories end in a zero block, so Lemma C1 makes each of them a *continuation* of the previous message's cell. They are therefore not independent rounds.
- Lean merges each such pair into one group, with round-by-round error $4/|E|$ (or $3/|E|$) for $y$ plus the next combiner, and $7/|E|$ for $r_m$ plus Keccak's $(r_{\mathrm{seg}}, r_{\mathrm{lane}})$ (`Theorem.lean:120`, `Front/BusGkr.lean:23-37`).
- Both merged errors are below $8/|E| = 2^{-125}$, so $\varepsilon^*$ is unaffected.
- The spec lists the merged messages as separate steps and never states the merge (D11). An adversary that queries the components one by one is simulated by an adversary that queries $T$ with the same count. This is why multi-call groups cost nothing in Model I, and it is exactly what Q2 must recover in the permutation model.

---

## 6. Theorem A_I (Model I)

### 6.1 Theorem A0 (clean compiler) [LIT + proved here]

Compile a grinding IOP with CDHZ Construction 11.7 applied to IOP' from Lemma G: every prover message gets its own Merkle oracle, each group its own oracle, and the nonce is the salt. Then every $t$-query quantum adversary has adaptive soundness error at most
$$\varepsilon_A(t) = 320(t+k+1)(t+k)\varepsilon^* + \frac{4(t+k+1)k}{2^{r_{\min}}} + \frac{640\,t(2t+1)^2 + 64\,q_\Pi\log_2\ell_{\max}}{2^\sigma} + \frac{960(t+1)(t+1+q_V+k)^2 + 480\,q_V^2(t+k+q_V+2)}{2^\sigma}.$$

*Proof.*
1. Lemma G gives IOP' an RBR error of $\varepsilon^*$.
2. CDHZ Thm. 6.9 bounds the state-restoration error.
3. CDHZ Thm. 8.3 gives the Merkle terms.
4. CDHZ Thm. A.1 combines them as $4\varepsilon_{sr} + 4\kappa_{\text{off}} + 4\kappa_{\text{on}} + 2q_V^2\kappa_{\text{com}}$, with every probability mass bounded by $t$ or $t+1$. ∎

Caveats on constants [I]:
- The argument order of $\kappa_{\text{on}}$ differs between Thm. 8.3 and Thm. A.1 as printed.
- Thm. A.1's proof is only a sketch.

**Knowledge form.** This uses Thm. 6.10 and Thm. 11.3, with $\kappa^* = \max_i 2^{-b_i}\kappa_i$ and $8\kappa_{\text{off}}$ in place of $4\kappa_{\text{off}}$. Transcribing Thm. 11.3 exactly is task Rd1.

### 6.2 Theorem A_I (leanVM's compiler)

**Theorem A_I.** The bound of §6.1 (soundness) and of §6.6 (knowledge soundness) holds for leanVM's compiled argument in Model I, once O1 to O5 hold, with O4's shared-oracle constants: the online Merkle coefficient is $80(k_c+2)$ in place of 240, so $960 \mapsto 320(k_c+2)$ in both formulas, and $2q_V^2\kappa_{\text{com}}$ uses $80(k_c+2t'+2)/2^\sigma$ at $t' = t+1+k+q_V$. At the measured parameters every number is the same (§6.5, O4).

**Direct form (new in v0.11, §8.3).** With (prefix) (§3), the same statement holds with Thm. 11.3's coefficient 4 replaced by $(1+\delta)$. It stays $\le 1$ up to $2^{60.84}$ at `bc52cb9742` and at `982946bf6b` ($C = 80$), against $2^{59.84}$ through Thm. 11.3. The Thm. 11.3 form remains the figure that does not rest on a direct argument.

| ID | Statement | Status (v0.8) |
|---|---|---|
| O1 | Plain messages are commitments under the identity scheme ($\mathsf{Id} \times \mathsf{MT}$) | **Proved** (§6.5) |
| O2 | One transcript oracle equals per-round oracles | **Proved** (§6.5). Lean gives H1 (`fits_leanVmVerifierProgram`, `same_sizes_same_skeleton`), H2 (`stream_unique`) and H3 (`group_start_along`, over the Lean sponge model; L9 links it to `Compile.run`) |
| O3 | Statement binding through $\mathrm{IV} = H(\mathsf{tag}\|\mathsf{bytecode})$ | **Proved**: CDHZ's committed relation with $n_y = 1$ (§6.5) |
| O4 | One hash oracle shared by all Merkle trees | **Proved line by line** (§6.5, Rd6, v0.7). $\kappa_{\text{online}}$ grows by $(k_c+2)/3 = 8/3$; no number changes. Tree shapes fixed before each root: verified (L10, v0.8) |
| O5 | The Lean certificate supplies CDHZ's hypotheses (§6.3) | **Machine-checked**: `KState` and CDHZ Def. 3.5 and 3.6, clauses (a) to (c), in Lean (L6 to L8) |

### 6.3 O5: from the Lean certificate to CDHZ's relaxed round-by-round knowledge soundness (revised in v0.5)

**What the Lean side established** [V: `pq-bridge-report.md`; statements spot-checked in the worktree on 2026-12-08]. The work is on branch `scratch/pq-bridge` (commit `b5859d3a7a`, not pushed), in `formal/lean_vm/LeanVM/Protocol/PQBridge.lean`: 52 theorems, no `sorry`, axioms only `propext`, `Classical.choice` and `Quot.sound`.
- **L2(a)** `prover_move_keeps_doom`: read, grind and commit moves keep $D$.
- **L2(b)** `group_escape`: at a boundary history with $D(h)$, the group's escape probability is at most $\varepsilon(h)$. Here `esc` is the escape probability under uniformly random challenges (`esc_sample`, `esc_query`).
- **L2(c)** `accept_not_doomed`, plus the following:
  - no history that ends in a challenge or an opening is a `Boundary`;
  - the escape of two consecutive samples is one double average (`esc_sample_sample`);
  - so merged groups are single groups. This is proved in general.
- **L3** `D_at_first_commit`: the certificate's doom holds at every reachable first-commitment history, **with no hypothesis on candidates**.
- **L3** `no_candidate_not_doomed_accept`: if no Johnson-list candidate of $W$ satisfies the leanISA relation, then no accepting reachable extension is doomed.
- `anyCert_bound` (`EndToEnd/Sound/Statements.lean`): $2^{-\min(b,64)}\,\varepsilon(h) \le 2^{-125}$ for **every** history $h$ [V: read in the clone].

**Correction to v0.1 to v0.4.**
- The old mapping assumed that $D$ at the first commitment holds exactly when the extractor fails (fact F4).
- L3 shows that $D$ holds there always; the extractor's failure enters only at the end, through `final`.
- So the old $\mathsf{KState}(\Pi_1) = [(x,w)\in R] \wedge \neg D$ was identically 0. It would have charged every accepting run, honest runs included, to an escape.
- The corrected mapping is below. It needs L3 in its unconditional form, which is stronger than F4.

**Definitions.**
- $\mathsf{Good}(W)$: some Johnson-list candidate of $W$, at level 0's threshold, satisfies the leanISA relation.
- $\mathsf{Ext}(W)$: the Lean extractor's output, the first such candidate.
- $\Pi_1$: everything the prover sends before the first challenge: the eight announced sizes, the first commitment $W$, and the first grind's nonce. There is no challenge before $W$ (`node_at_C0`, `no_challenge_C0`). In Lean the nonce is a separate prover move, so the first-message state runs from $W$ to the first challenge. Splitting it at $W$ would break clause (a): with $w \notin R$ and $\mathsf{Good}(W)$, it would make the state 0 at $W$ and 1 at the nonce [V: report 2, L8 deviation 1].
- $R'$: the output relation, taken as trivial (the argument just accepts). There is no proximity parameter, so $\delta = 0$.

$$\begin{aligned}
\mathsf{KState}(x, \bot, w) &:= [(x,w) \in R] \\
\mathsf{KState}(x, \Pi_1, w) &:= [(x,w) \in R] \wedge \mathsf{Good}(W) \\
\mathsf{KState}(x, tr, w) &:= \mathsf{Good}(W) \vee \neg D(h(tr)) \quad \text{(longer partial transcripts)} \\
\mathsf{KState}(x, tr, w) &:= [V \text{ accepts}] \quad \text{(full transcripts)} \\
E_{RRBR}(x, \Pi_1\|\rho_1, w) &:= \mathsf{Ext}(W), \qquad E_{RRBR}(x, tr\|\rho_i, w) := w \ (i \ge 2).
\end{aligned}$$

**Lemma O5.** $\mathsf{KState}$ is a knowledge state function (CDHZ Def. 3.5). With $E_{RRBR}$, IOR' has relaxed round-by-round knowledge errors $\kappa_i = \varepsilon_i$, the certificate's group bounds (Def. 3.6). After Lemma G, $\kappa^* = \max_i 2^{-b_i}\kappa_i \le 2^{-125}$ by `anyCert_bound`.

*Proof.*
1. **Empty transcript.** True by definition.
2. **Prover moves.**
   - From $\bot$ to $\Pi_1$: if $(x,w) \notin R$, then $\mathsf{KState}(\Pi_1, w) = 0$.
   - Later moves: $\mathsf{KState} = 0$ means $\neg\mathsf{Good}(W) \wedge D(h)$, and $D$ persists by L2(a).
3. **Round 1** (the group after $\Pi_1$, which starts with the OOD sample).
   - $\mathsf{KState}(\Pi_1, \mathsf{Ext}(W)) = \mathsf{Good}(W)$.
   - So Def. 3.6's bad event is $\neg\mathsf{Good}(W) \wedge \exists w\,\mathsf{KState}(\Pi_1\|\rho_1, w) = 1$, that is, $\neg\mathsf{Good}(W) \wedge \neg D(h(\Pi_1\|\rho_1))$.
   - $D$ holds at $\Pi_1$ by L3. So this event is an escape of the group, of probability at most $\varepsilon(h)$ by L2(b).
4. **Rounds $i \ge 2$.** The bad event is $\neg\mathsf{Good} \wedge D(h) \wedge \neg D(h\|\rho_i)$: an escape, at most $\varepsilon(h)$.
5. **Last round, into the full transcript.** The bad event is $\neg\mathsf{Good} \wedge D(h_k) \wedge [V\text{ accepts}]$. Acceptance with $\neg\mathsf{Good}$ forces $\neg D$ at the full history (`no_candidate_not_doomed_accept`). So this is again an escape of the last group, opening queries included (`esc_query`).
6. **If $\mathsf{Good}(W)$,** $\mathsf{KState}$ is 1 on every partial transcript after $\Pi_1$, so no round can be bad. ∎

Two notes:
- The classical Lean chain (`romSound` with `doomed_of_not_extracted`) is the classical shadow of this construction: extraction failure plus acceptance implies a group escape.
- A "sticky" $\mathsf{KState}$ (once 0, always 0) would fail Def. 3.5's full-transcript clause. The definition above charges each escape to its own round instead.

**Lean status (v0.6)** [V: `pq-bridge-report-2.md`; statements and the absence of `sorry` checked in the worktree on 2026-12-09]:
- **L6, done.** `first_commit_decomp` and `D_at_first_commit'` (`PQBridge.lean:876`, `905`): every reachable history ending in its first commitment carries doom, with no decomposition hypothesis.
- **L8, done.**
  - `KState` (`:1257`) is the definition above, with the first-message window running to the first challenge.
  - (a) `kstate_prover_move` (`:1539`).
  - (b) `kstate_group` (`:1608`). The pre-state is evaluated at $E(h, w)$, as in CDHZ Def. 3.6. After the first group the state does not depend on its witness, so "$E$ = identity afterwards" changes nothing.
  - (c) `accept_not_doomed_of_not_good` (`:1405`). Here `Good` is exactly what `goodRun_cand` returns.
- **L7, done against a Lean sponge model.** `group_start_along` (`:1094`) holds over `runHist`, a Lean definition of the sponge run, and `run_*_sponge` give each `Compile.run` clause's sponge update.
  - After a scalar or a commitment, the group's first permutation takes a block with a nonzero tag lane.
  - After a grind, the nonce's own block carries tag 4.

**Not needed, and why:**
- **The empty-transcript clause.** The certificate's $D$ starts at `False`, so CDHZ's *soundness* clause on the initial state (Def. 3.3) is not an instance. The *knowledge* form used here sets $\mathsf{KState}(\bot, w) = [(x,w) \in R]$ by definition, so nothing is required.
- **Admissibility of the announced sizes.** It is not part of `RelW` or `Good`. On reachable histories it follows from `good_of_readSizes`.
- **Whether every full history contains a challenge.** This affects only a degenerate history's state; (a) to (c) do not use it.

**Open, formalization only (L9).** The remaining step is one theorem from `Compile.run` to `runHist`, replacing the per-clause equations. Two things are missing:
- The real run's log also contains the Merkle permutations, so the statement must be about the sponge state, or the log filtered by call site.
- A supply-shifting lemma.

This step does not affect the paper proof of O2, which uses the clause equations.

Inferred [I]: $E_{RRBR}$ must be deterministic polynomial time (Def. 3.6). Johnson-radius list decoding of level 0's code is polynomial for the codes used, and this affects only extraction time, not the error.

### 6.4 Numbers at the measured parameters [V: script Section 1, with $k = 546$, $q_V = 13708$ Lean units, $r_{\min} = 128$]

| $t$ | $\varepsilon_A(t)$ | Dominant term |
|---|---|---|
| $2^{48}$ | $2^{-20.68}$ | Fiat-Shamir lifting |
| $2^{56}$ | $2^{-4.68}$ | same |
| $2^{58}$ | $2^{-0.68}$ | same |

- The bound is $\le 1/2$ up to $2^{57.84}$ and $\le 1$ up to $2^{58.34}$; the closed form is $(125 - \log_2 320)/2$.
- Every Merkle term is below $2^{-64}$ at $t = 2^{60}$ for $k_c = 6$ (the offline term and the shared-oracle online term are both $2^{-64.68}$). With the unconditional $k_c = 546$ the online term is $2^{-58.58}$ at $2^{60}$ [V: script v0.8].
- With 128-bit challenges, the guessing term is $2^{-56}$ at $t = 2^{58}$.
- *These are `ca09ce81`'s numbers. For `bc52cb9742` and `982946bf6b`, see §1 and §6.6.*

---

### 6.5 Proofs of the bridging obligations O1 to O4

All four are stated in Model I: the transcript oracle $T$ and the hash oracle $H$ (Keccak-256 read as a random oracle on byte strings) are independent. The target is CDHZ Construction 11.7, which has round oracles $f^{FS}_i$, commitment oracles $f^{VC}_i$ for $i \in [k + n_y]$, an index attached to each commitment, and a verifier that rejects repeated indices [V: CDHZ p. 81].

**Lemma L (length classes) [proved here].** In Model I, the restrictions of $H$ to pairwise disjoint input sets are independent uniformly random functions. One query to $H$ is one query to the combined oracle on their disjoint union, by the same argument as Lemma O2.

leanVM's $H$-inputs fall into four disjoint length classes:
- Merkle nodes: 64 bytes.
- Level-0 leaves: 512 bytes.
- Deeper leaves: 256 bytes.
- The IV input, $\mathsf{tag}\|\mathsf{bytecode}$: $9 + 8n$ bytes (the 9-byte tag `leanvm-v1` plus $n$ 8-byte words). This is $1 \bmod 8$, so it never equals 64, 256 or 512.

[V: lengths from report A1 and A6; I: $n \ge 1$.] So the IV hash has its own independent oracle. All trees share the node class, and the trees at levels $\ge 1$ also share the 256-byte leaf class.

#### O1. Plain messages [proved here]

**Lemma O1.** Let $\mathsf{Id}$ be the identity commitment on plain strings:
- $\mathsf{Commit}(a) = (\mathsf{cm} = a, \mathsf{td} = \bot)$;
- the opening proof is empty;
- $\mathsf{Check}(\mathsf{cm}, Q, \mathsf{ans}) = [\mathsf{cm}[Q] = \mathsf{ans}]$, with no oracle queries.

For CDHZ's Merkle scheme MT, let $\mathsf{VC}' = \mathsf{Id} \times \mathsf{MT}$ be the product scheme, with commitment $(a, \mathsf{rt})$ and multi-extractor $(a, \mathsf{MTMultiExtract}(\cdot))$. Then $\mathsf{VC}'$ has exactly the multi-extractability errors of MT in Thm. 8.3. A round with no oracle part uses $\mathsf{Id}$ alone, whose errors are all 0.

*Proof.* We check the five properties of CDHZ Def. 7.3 in turn.
1. **Simulation.** The emulated oracle is unchanged.
2. **Commutativity.** $U_{\mathsf{MultiExtract}'} = U_{\mathsf{Id}} \circ U_{\mathsf{MultiExtract}}$, where $U_{\mathsf{Id}}$ copies $a$ from the commitment register $\mathcal X_2$ into $\mathcal Y_2$. It touches neither $\mathcal S$ nor $\mathcal X_1\mathcal Y_1$, so it commutes exactly with every oracle query and with $U_{\mathsf{MultiExtract}}$. Hence $\kappa_{\text{com}}$ is unchanged.
3. **Correctness.** Plain positions are extracted as $a$ and always open validly, so the MT part decides.
4. **Offline extractability.** $\mathsf{Check}'$ accepts plain answers if and only if $\mathsf{ans} = a[Q]$, which equals the extracted value deterministically. So any failure is an MT failure.
5. **Online indistinguishability.** The plain extraction depends only on $\mathcal X$, so online and offline extraction agree on it. ∎

Consequence: CDHZ's Fiat-Shamir input contains every commitment $(\mathsf{idx}, \mathsf{cm})$ in the clear. With $\mathsf{VC}'$ that means the plain scalars appear in the clear, which is what leanVM's transcript does.

Caveat [I]: CDHZ fix a common oracle output length $\sigma$. $\mathsf{Id}$ changes only the commitment length, and Def. 7.3's tuple set $\mathsf{TpIC}$ already allows per-commitment lengths $\sigma_i$.

#### O2. One transcript oracle [proved here, conditional on Lean L4]

CDHZ Def. 6.1 already treats the round randomness as one function: $\mathsf{rnd}(i, \cdot) = \mathsf{rnd}_i(\cdot)$, queried in superposition over $(i, x)$ [V: p. 41]. So O2 reduces to the encoding argument, which is the working-notes proof, reproduced here.

Under the layout facts (H1) to (H3) (Lean L4: layout determinism, injectivity, and round separation by nonzero group-start blocks):
- each cell $g(\mathsf{Enc}_i(z)\|0^j)$ with $j < m_i$ is a distinct entry of the random table, by Lemma C1;
- so $f_i(z) := (g(\mathsf{Enc}_i(z)\|0^j))_{j<m_i}$ are independent uniform functions, and the remaining entries form an independent $g'$.

The simulation:
- A $g$-query decodes $w \mapsto (i, z, j)$ reversibly and makes one query to $\mathsf{rnd}(i, z)$.
- Entries outside the image are answered from $g'$, which the simulator samples itself with a $2t$-wise independent function.
- An empty salt in a 0-bit round only restricts the prover of Def. 6.1.

So $t$ queries to $g$ cost at most $t$ queries to $\mathsf{rnd}$. Merged groups are single values of $i$. ∎

#### O3. Statement binding through the IV [proved here: it is CDHZ's committed relation with $n_y = 1$]

**Lemma O3.** leanVM's statement is (bytecode, public input $p$), and its transcript sees $(\mathrm{IV}, p)$. Set things up as follows:
- the explicit instance is $x := p$;
- there is one implicit instance, $y_1 :=$ bytecode ($n_y = 1$);
- $\mathsf{VC}^y_1$ is CDHZ's Merkle scheme with one leaf (depth 0) over the alphabet of tagged bytecodes, with no salt;
- its commitment is $\mathsf{rt} = H(\mathsf{tag}\|\mathsf{bytecode}) = \mathrm{IV}$, on the IV length class, which is its own index by Lemma L.

Then:
- leanVM's statement is CDHZ's committed instance $\mathsf{cx} = (p, (\mathsf{idx}^y, \mathrm{IV}))$ [V: CDHZ Def. 11.2];
- Construction 11.7's Fiat-Shamir input begins with $(x, (\mathsf{idx}^y_j, \mathsf{cm}^y_j))$, which is leanVM's seed $(\mathrm{IV}, p)$ [V: p. 81; report A1];
- the verifier's own recomputation of IV from the bytecode is the opening $Q^y = \{1\}$, $\mathsf{ans}^y = $ bytecode, checked by $\mathsf{VC}^y.\mathsf{Check}$.

So statement binding is inside Thm. 11.3 itself:
- If the extracted bytecode differs from the verifier's, two database entries have the same digest. That is the offline-extractability event, through the $q_y = 1$ in $\kappa_{\text{offline}}$'s query-set argument.
- Extracting the bytecode costs the $\kappa_{\text{extract}}$ term with $n = n_y = 1$, at most $8\ell_{\max}/2^\sigma$.

No separate argument is needed. ∎ (Remark 11.5 of CDHZ: with $n_y = 0$ the $\kappa_{\text{extract}}$ term vanishes, which is the case v0.1 used.)

#### O4. One hash oracle for all trees [proved here, line by line (task Rd6, v0.7); one constant changes, no number does]

**Setting.**
- leanVM's trees share the node class and, at levels $\ge 1$, the 256-byte leaf class. No tree index enters any hash input [V: report A6].
- CDHZ give every commitment its own oracle:
  - Def. 7.1(1) makes repeated indices extract to $\bot$;
  - Thm. 8.4's conditions 2 and 3 quantify over distinct indices;
  - every game in Sections 9 and 11.4 outputs 1 only when indices are distinct;
  - Construction 11.7's verifier rejects repeated indices (step 2) [V: CDHZ pp. 49, 53-54, 59 onward, 81].
- CDHZ say why: they "domain separate $f^{VC}$ into $k$ oracles for better bounds" [V: CDHZ §2.1]. Rd6 finds exactly where the better bound comes from (step (c) below).

**Def. 7.3' (shared oracle).**
- **The oracles.** $H_{MT}$ is $H$ restricted to the three Merkle classes (64, 256 and 512 bytes). By Lemma L it is one uniformly random function on their union. The IV keeps its own class $H_{IV}$ (Lemma L, §6.5 above).
- **Tuples.** A tuple of commitments $\mathsf{tic}$ carries no indices. Its positions fix the schemes, as in CDHZ.
- **Extractor.** $\mathsf{MultiExtract}'(\mathsf{tic}, D)$ runs $\mathsf{MTExtract}_{d_i}(\mathsf{rt}_i, D)$ for every Merkle position $i$, on the one database $D$ of $H_{MT}$. It copies the plain part of each position (O1's $\mathsf{Id}$), and it extracts the IV from $D_{IV}$. The depth $d_i$ is read from earlier positions: the announced sizes (plain) and the bytecode length (from the IV's extraction) (step (j) below).
- **Admissibility.** Def. 7.1(1) is dropped. Def. 7.1(2) (prefix consistency) still holds, since position $i$'s output depends only on $\mathsf{rt}_i$, the databases and positions before $i$.
- **The parameter $k_c$.** It is the largest number of Merkle roots in one tuple:
  - $k_c = 6$ at `ca09ce81` and `bc52cb9742`, 7 at `982946bf6b` (stack up to $2^{32}$; L17 §1): one tree per WHIR level, 3 to 6 per proof at the older pins, 6 at `stack_log` 28 to 30 [V: L10 §1(d), computed on a transcription of `derive_config`, not by running the Rust];
  - $k_c \le k = 546$ always, since each round has at most one root.

**Lemma O4 (revised in v0.7).** Under Def. 7.3', Merkle trees on the shared oracle $H_{MT}$ are post-quantum multi-extractable with these errors:

| Error | Def. 7.3' (shared) | CDHZ Thm. 8.3 (separate) | Change |
|---|---|---|---|
| $\kappa_{\text{com}}(t)$ | $80(k_c + 2t + 2)/2^\sigma$ | $240(t+1)/2^\sigma$ | none once $t + 1 \ge k_c$ |
| $\kappa_{\text{extract}}$ | $8n\ell_{\max}/2^\sigma$ | same | none |
| $\kappa_{\text{offline}}$ | $160\,w_{VC}t^2/2^\sigma + 16 q_s\log\ell_{\max}/2^\sigma$ | same | none |
| $\kappa_{\text{online}}$ | $80(k_c+2)\,w_{VC}\,t^2/2^\sigma$ | $240\,w_{VC}\,t^2/2^\sigma$ | factor $(k_c+2)/3$ |

Lemma 11.6 and Thm. 11.3 hold for Construction 11.7' (below) with these errors in place of Thm. 8.3's.

**Correction to v0.4 to v0.6.** Step (c) claimed that online instability keeps CDHZ's $3t/2^\sigma$. That was wrong.
- It counted $j$ *commitments*, but CDHZ's online partition is over $j$ recorded *tuples*. Each tuple holds up to $k + n_y$ commitments: every Fiat-Shamir query records the whole prefix (Construction 11.9 step 2c, Construction 11.11 step 8).
- With separate oracles, a tuple puts at most one root into any one database. That is the "unique $i'$ with $\mathsf{idx}_{i'} = j'$" in Lemma 8.8's proof.
- With one shared oracle, a tuple puts up to $k_c$ roots into it.
- So $\kappa_{\text{online}}$ grows by $(k_c+2)/3$: 1.42 bits at $k_c = 6$, and 7.51 bits at the unconditional $k_c = 546$.
- The other three errors do not change.

**Effect on the numbers [V: script v0.8, Section 1c].** At $t = 2^{58}$ (knowledge form):
- the online term moves from $2^{-72.09}$ to $2^{-70.68}$ at $k_c = 6$, or to $2^{-64.58}$ at $k_c = 546$;
- the commutation term moves from $2^{-161.61}$ to $2^{-162.19}$;
- the total stays $2^{-0.68}$, and the bound stays $\le 1/2$ up to $2^{57.84}$ and $\le 1$ up to $2^{58.34}$, for both values of $k_c$;
- recursion keeps 56.30, 54.29 and 52.29 bits at depths 1, 2 and 3.

*Proof.* The steps follow CDHZ's text in order. Each one says what CDHZ use the separate oracles or distinct indices for, and what replaces it.

**(a) Thm. 8.4's conditions on one database.**
- **Condition 1** holds by Def. 8.2.
- **Condition 2'.** Let $D \in P_{\text{nocol}}$ and take any commitments $(\mathsf{rt}_i)$, repetitions allowed. If every check passes but some opening differs from its extraction, then two hashing paths to the same root differ. That is a collision in $D$.
  - This is CDHZ's own argument [V: p. 56]. It never compares two databases.
  - Collisions across trees, and between a node input and a leaf input, are collisions in $D$ too, so they are inside $P_{\text{col}}$.
  - Shared subtrees and repeated roots extract identically from every root that reaches them, so they are harmless.
- **Condition 3.** Extraction outputs subtrees that are valid in $D$ (CDHZ's argument, per commitment).

**(b) Offline instability (Lemma 8.7).** $D$ has at most $t$ entries, so a fresh query creates a collision with probability at most $t/2^\sigma$, and no query removes one. Unchanged.

**(c) Online instability, corrected (Lemma 8.8').** Fix $j$ tuples with at most $k_c$ Merkle roots each, a database $D$ with $|D| = t$, and a fresh input $x$. Let $R \le jk_c$ be the number of distinct roots among the tuples. Lemma 8.6 [V: CMS19 Lemma 6.5] says a root's extraction can change only if $y \in \{\mathsf{rt}\} \cup \mathrm{HP}(D)$, at any fixed depth. So
$$\Pr_y\big[\exists\,\mathsf{tic}_i \text{ whose extraction changes}\big] \le \Pr_y\Big[y \in \textstyle\bigcup_i \mathrm{roots}(\mathsf{tic}_i) \cup \mathrm{HP}(D)\Big] \le \frac{R + 2t}{2^\sigma} \le \frac{(k_c + 2)\,t}{2^\sigma}.$$
- For one tuple ($j = 1$) this reads $(k_c + 2t)/2^\sigma$.
- For $H_{IV}$, every tuple holds the single IV root, so CDHZ's $3t/2^\sigma$ stands.

**(d) Commutativity (Lemma 9.2).**
- First claim, $[O_{std,i}, O_{std,j}] = 0$: with one oracle only $i = j$ remains. CDHZ's proof covers it (the two CNOTs commute) [V: p. 58].
- Second claim:
  - $U_{\mathsf{MultiExtract}'}$ is controlled on $\mathsf{tic}$ alone. With no other databases to condition on, $U^{\mathsf{tic}}_{\mathsf{MultiExtract}'}$ acts on $\mathcal Y$ and $D$.
  - It applies $X^{\mathsf{tdm}}$ according to the cell of the partition $P^{(\mathsf{tic})}_{\text{online}}$ that holds $D$.
  - Lemma 3.1 and Corollary 5.6 then give $80\,I(P^{(\mathsf{tic})}_{\text{online}}, t+1) \le 80(k_c + 2t + 2)/2^\sigma$ by (c).

**(e) Correctness (Lemma 9.3, with Lemma 9.5).**
- **The projector step.** CDHZ multiply $\prod_{i\in W}\hat P^{(x_i,y_i)}_{D_{\mathsf{idx}_i}}$ over distinct registers and treat it as one projector $\hat P^{(x,y)}$ [V: p. 61]. On one register the same holds, as follows.
  - Let $U := \bigotimes_{z \in x_1 \cup x_2} F_{D[z]}$. Each $F_{D[z]}$ is a local involution, and $P^{(x_1,y_1)}$ is diagonal on the coordinates in $x_1$. So $\hat P^{(x_1,y_1)} = UP^{(x_1,y_1)}U$, and likewise for $x_2$.
  - Hence $\hat P^{(x_1,y_1)}\hat P^{(x_2,y_2)} = U P^{(x_1,y_1)}P^{(x_2,y_2)} U$.
  - This is $\hat P$ of the concatenation when the two agree on shared points, and 0 when they conflict.
  - Repeated points already occur inside one Merkle opening (path nodes shared by several queries), so CDHZ's single-commitment case already needs this reading of Def. 8.1.
- **The bound.** Lemma 9.5 applies with $n' = |\bigcup_i x_i| \le |W|\,q_2$.
- **The rest.** The distinct-index output condition becomes "true". $\mathrm{Val}(G_3) = 0$ by Condition 3. The bound $8nq_2/2^\sigma$ is unchanged.

**(f) Offline extractability (Lemma 9.6).**
- **$G_0 = G_1$ and $G_2 = G_3$:** Condition 1; Open and OutputIO make no queries.
- **$G_1 \to G_2$:**
  - The two products over $[k]\setminus W$ and $W$ are each one projector on $D$, by (e).
  - The triangle inequality around $U_{\mathsf{MultiExtract}'}$ gives $2\sqrt{2q_1/2^\sigma}$, as in CDHZ [V: pp. 63-64].
- **$G_3$, first term (conditioned on $D \in P_{\text{nocol}}$):** it is 0 by Condition 2'. Condition 2' needs no distinctness, so the distinct-index conjunct is simply dropped.
- **$G_3$, second term:**
  - Corollary 5.8 with the measurement $M = P_{\text{col}} \otimes I + P_{\text{nocol}} \otimes X$, which is diagonal in $D$ and so commutes with $P^{(t)}_{\text{size}}$ and with $U_{\mathsf{MultiExtract}'}$;
  - Corollary 5.6 with (b);
  - the sum over oracles of each oracle's mass becomes the mass of $H_{MT}$ plus that of $H_{IV}$, still at most $w_{VC}$.
- **Result:** $160\,w_{VC}\,t^2/2^\sigma + 16q_1/2^\sigma$, unchanged.

**(g) Online indistinguishability (Lemma 9.7, with Lemmas 9.10 to 9.14).**
- **Lemmas 9.10 to 9.13** are algebra about $\mathsf{Split}$, which is controlled on $D$ in the computational basis and swaps record registers. They hold verbatim.
- **The fact that $U_{\mathsf{MultiExtract}'}$ commutes with $\mathsf{Split}$:** both are diagonal-controlled on $D$ and act on disjoint other registers.
- **Lemma 9.14:**
  - CDHZ split $\prod_{\mathsf{tic}\in S}\mathsf{Split}_{\mathsf{tic}}$ into a part controlled on the other databases and a part of Theorem 5.4's form on $D_{j'}$.
  - With one database, $\prod_{\mathsf{tic}\in S}\mathsf{Split}_{\mathsf{tic}}$ *is* of Theorem 5.4's form for $P^{(\mathsf{tic}_i)_{i\in[j]}}_{\text{online}}$, a partition of $D$ with $j = |S| \le t$.
  - So the commutator is at most $80\,I \le 80(k_c+2)t/2^\sigma$ by (c).
- **Lemma 5.7:**
  - the $\mathsf{Record}$ term vanishes by Lemma 9.13;
  - the $U_{\mathsf{MultiExtract}'}$ term vanishes by the commutation above;
  - the oracle terms sum to $t\cdot 80(k_c+2)t/2^\sigma \cdot w_{VC}$ (the $H_{IV}$ term is at most that).
- **Result:** $\kappa_{\text{online}} \le 80(k_c+2)\,w_{VC}\,t^2/2^\sigma$.

**(h) Thm. 8.4's assembly.** $\kappa_{\text{sim}} = 0$ [V: Zhandry, as in CDHZ p. 70].

**(i) Section 11 under Construction 11.7'.**
- **Construction 11.7'.** It is Construction 11.7 with these changes:
  - no index choice (prover step 2);
  - no index check (verifier step 2);
  - Fiat-Shamir inputs $(x, \mathsf{cm}^y, (\mathsf{cm}^p_j)_{j\le i}, (\tau_j)_{j\le i})$ without indices, which is what leanVM's transcript absorbs;
  - every VC query goes to $H$ (classes $H_{MT}$ and $H_{IV}$).
- **Constructions 11.8 and 11.9:**
  - tuples and the salt $\sigma_1$ lose their indices;
  - $U^{sr}$ keeps its form;
  - query counts and masses are unchanged.
- **Lemma 11.10:**
  - Construction 11.11 sets $b_{\text{idx}} := 1$, and G0's verifier has no index check, so both sides of the comparison drop the same conjunct.
  - Equation (9) uses $\kappa_{\text{com}}$ at $t+1+k+q_V$, and Equation (10) uses $\kappa_{\text{online}}$. Both now carry the constants of the table.
- **Lemma 11.12:**
  - $b_{\text{idx}} := 1$, so the event $E_1$ becomes $\{b_{VC} = 1\}$.
  - Case 4's decider checks distinct output indices over $n'_y$ entries. That is vacuous for leanVM ($n'_y = 0$).
  - Construction 11.13's offline adversary outputs its commitments on the shared oracles, and (f) bounds $F_1$ and $F_2$ as in CDHZ.
- **Lemma 11.14:**
  - $b_{\text{idx}} := 1$;
  - $\kappa_{\text{extract}}$ comes from (e) with $n = n_y = 1$, on $H_{IV}$.
- **Lemma 11.15** discards the conjunct $b_{\text{idx}} = 1$; here there is nothing to discard.
- **Thm. 11.3's commutation error** is $\kappa_{\text{com}}$ from (d).

**(j) Tree shapes are fixed before each root [V: L10 report; proof here].**
- CDHZ fix each scheme's length $\ell_i$. leanVM's tree shapes depend on the proof's shape: 15 values of `stack_log` times 4 rates, so 60 shapes [V: L10 §1(d)].
- **What L10 verified at `ca09ce81`:**
  - **One tree per WHIR level.** An execution proof has one tree per WHIR level: 3 to 6 trees at `ca09ce81`, so $k_c = 6$ there (L10 §0, §1(d)); 7 at `982946bf6b` (L17 §1).
  - **No Keccak-batch tree.** There is no separate Keccak-batch tree in an execution proof. The Keccak states sit in the stacked level-0 commitment.
    - The "Keccak batch root" of report A6 belongs to `verify_keccak_batch`, a separate proof type called only from tests and benches.
    - Its shape comes from function arguments that are written into the public input.
    - v0.7's reading of report A6 here was wrong.
  - **Shape inputs.** Each tree's depth, its leaf size and level 0's lane count are functions of three things only (L10 §1(b), with the chain):
    - the eight announced scalars;
    - the bytecode length;
    - constants.
  - **Later levels.** A later level's depth uses only the *number* of fold rounds, never the challenges' values (`whir.rs:264`). Everything it depends on is absorbed before that tree's root.
  - **No length fields.** The proof has no length fields. The path length is the caller's height, and a shifted length misaligns the front and back cursors, which `ProofNotConsumed` or `ProofExhausted` catches (L10 §1(c)). So no protocol finding.
- **The bytecode length is not a plain position.**
  - The level-0 depth uses $\log_2$ of the bytecode length (`layout.rs:618`, `625`).
  - The bytecode is the implicit instance, committed by the IV.
  - So $\mathsf{MultiExtract}'$ reads it from the IV's extraction from $D_{IV}$. The IV commitment is the first position of every tuple (CDHZ put the $y$-commitments first). On $\bot$ it uses a fixed default depth; that case never meets a passing IV check.
  - Prefix consistency (Def. 7.1(2)) holds.
- **Why this costs nothing.** Position $i$'s extraction now depends on $D_{MT}$ and, through the depth, on $D_{IV}$. That is exactly the multi-oracle form CDHZ's proofs are written for. Lemmas 8.8, 9.2 and 9.14 each fix the other databases $(D_i)_{i \ne j'}$ while one database is queried.
  - **A query to $H_{MT}$.** $D_{IV}$ is held fixed, so every depth is fixed. Lemma 8.6 then applies at each depth, and (c) gives $(jk_c + 2t)/2^\sigma$.
  - **A query to $H_{IV}$.** $D_{MT}$ is held fixed. A tuple's output can change only if its IV extraction changes. So Lemma 8.6 gives at most $(j + 2t)/2^\sigma \le 3t/2^\sigma$, CDHZ's own value.
  - **Condition 2'.** If the IV check passes on a collision-free $D_{IV}$, the extracted bytecode is the verifier's. So extractor and verifier use the same depths, and CDHZ's collision argument applies.
  - **Level-0 leaves.** The verifier inserts $64 - \mathsf{lanes}$ zero words in front of each row, so $\Sigma_0$ is the set of such 512-byte strings, and $\mathsf{lanes}$ is fixed by the same inputs.
    - $\mathsf{MTExtract}$ searches only $\Sigma_0$ (CDHZ's step 4), so a preimage outside it extracts to $\bot$.
    - Condition 2' is unaffected, because the verifier always hashes a $\Sigma_0$-shaped input.
  - **Lengths elsewhere.** CDHZ's bounds use lengths only through $\ell_{\max}$.
- **Not covered by L10 [I]:** the recursion guest's verifier (`guests/`, `crates/aggregation`), a separate implementation. It matters only for Theorem C (§8), and is task L12.

The cost is zero. ∎

**Status:**
- O4 is proved. Its code facts are verified by L10.
- The step-by-step list (a) to (j) is complete for the parts of Sections 8.3, 9 and 11.4 that Theorem A_I uses.
- Theorem 11.3's other inputs (Thm. 6.10 and Lemma 11.15's use of Lemma 4.4) never see the commitment oracles.

### 6.6 Knowledge-soundness form (CDHZ Thm. 11.3, transcribed; task Rd1 done)

**Theorem 11.3 as stated** [V: CDHZ pp. 78-79]:
$$\kappa_{\mathsf{NRDX,ext}} \le \max_{w_{FS}+w_{VC}+w_{ME} \le t}\Big(4\kappa^{sr}_{\mathsf{IOR}} + 4\kappa_{\text{extract}}(2t+1, \dots, n_y) + 8\kappa_{\text{offline}}(2t+1, \dots, q_y + q_\Pi + \ell_{\max}n'_y) + 4\kappa_{\text{online}}(t+1+q_V+k+q_{\hat{CR}}+q_{\hat{CR}'}, \dots)\Big) + 2q_V^2\,\kappa_{\text{com}}(t+1+k+q_V, \dots).$$

**Plugging in** Thm. 6.10 ($\kappa^{sr} \le 80(t+k+1)(w_{FS}+k)\kappa^* + (t+k+1)k/2^{r_{\min}}$) and Thm. 8.3, with every mass bounded by $t$ and $q_D := q_{\hat{CR}} + q_{\hat{CR}'}$:
$$\kappa_{KS}(t) \le 320(t+k+1)(t+k)\kappa^* + \frac{4(t+k+1)k}{2^{r_{\min}}} + \frac{32\,n_y\ell_{\max} + 1280\,t(2t+1)^2 + 128\,(q_y+q_\Pi+\ell_{\max}n'_y)\log_2\ell_{\max}}{2^\sigma} + \frac{960(t+1+q_D)(t+1+q_V+k+q_D)^2 + 480\,q_V^2(t+2+k+q_V)}{2^\sigma}.$$

**leanVM's values** [V unless marked]:
- $n_y = 1$, $n'_y = 0$, $q_y = 1$;
- $q_D = 1$ [I: one $H$-query to check the bytecode commitment];
- $q_V = 13708$, $k = 546$, $r_{\min} = 128$, $\sigma = 256$, $\kappa^* = 2^{-125}$;
- $q_\Pi \le 1024$ and $\ell_{\max} \le 2^{34}$ [I].

**Result** [V: script v0.4, Section 1b; unchanged under O4's shared-oracle constants, script v0.8, Section 1c]: the bound is $\le 1/2$ up to $t = 2^{57.84}$ and $\le 1$ up to $2^{58.34}$, **the same 58.34 bits as the soundness form.** At $t = 2^{58}$:
- the dominant term is $2^{-0.68}$;
- the offline Merkle term is $2^{-69.68}$;
- the online Merkle term is $2^{-70.68}$ at $k_c = 6$ (CDHZ's separate oracles: $2^{-72.09}$; unconditional $k_c = 546$: $2^{-64.58}$);
  - *v0.9 note:* the IV digest shares Keccak-256 with the trees, so if it counts as one more root per recorded tuple (as the Lean bundle `permMerkleErrors` suggests with `kc + 1`), use $k_c + 1 = 7$. The online term becomes $2^{-70.51}$ and nothing else moves [V: script v0.9, `theorem_A_KS` at $k_c = 7$];
- the $\kappa_{\text{extract}}$ term from the bytecode commitment is $2^{-217}$.

**At leanVM `main`** [V: script v0.11; $\kappa^* = 2^{-128}$, $r_{\min} = 192$, $C = 80$, terms at $t = 2^{58}$]:
- `bc52cb9742` ($k = 800$, $q_V = 12{,}767$, $k_c = 6$, $\ell_{\max} = 2^{34}$): $\le 1$ up to $2^{59.84}$. Leading term $2^{-3.68}$, Merkle offline $2^{-69.68}$, online $2^{-70.68}$, guessing $2^{-122.36}$, commutation $2^{-162.40}$.
- `982946bf6b` ($k = 850$, $q_V = 13{,}787$, $k_c = 7$, $\ell_{\max} = 2^{36}$): $\le 1$ up to $2^{59.84}$. Leading term $2^{-3.68}$, Merkle offline $2^{-69.68}$, online $2^{-70.51}$, guessing $2^{-122.27}$, commutation $2^{-162.18}$.
- **Direct form:** §8.3 removes the coefficient 4, giving $2^{60.84}$ at both pins.

### 6.7 The commutator constant: 80 or 24 (provisional, new in v0.9)

- **What is formalized** [V, §2.3]: VCVio proves CDHZ's Cor. 5.6, the commutator bound for a purified measurement, with constant 24 instead of 80.
- **Where the 80 enters Section 6** [V: CDHZ pp. 43 to 46]: Thms. 6.9 and 6.10 go through Lemma 6.6, which uses Lemma 6.7, whose proof applies Cor. 5.8 and then Cor. 5.6. Nothing else in that chain carries the 80.
- **So** [I until the CDHZ authors confirm; asked 2026-12-14]: $\kappa^{sr} \le 24(t+k+1)(w+k)\kappa^* + (t+k+1)k/2^{r_{\min}}$, and the knowledge form's leading term becomes $96(t+k+1)(t+k)\kappa^*$.
- **The Merkle terms keep CDHZ's constants.** I have not checked whether Sections 8 and 9 use only Cor. 5.6 or Thm. 5.4 with general unitaries. Those terms are $2^{-69.7}$ or smaller either way.
- **Numbers** [V: script v0.9, Section 1d, knowledge form, $k_c = 6$]:

| Constant | $\le 1/2$ at | $\le 1$ at | Gap to Grover | Total at $t = 2^{58}$ | Recursion $d = 1, 2, 3$ |
|---|---|---|---|---|---|
| 80 (CDHZ) | $2^{57.84}$ | $2^{58.34}$ | 4.31 bits | $2^{-0.68}$ | 56.30, 54.29, 52.29 |
| 24 (VCVio) | $2^{58.71}$ | $2^{59.21}$ | 3.44 bits | $2^{-2.42}$ | 57.16, 55.16, 53.16 |

- **The headline stays 58.34 bits** until the substitution is confirmed.

### 6.8 O1 to O5 at leanVM `main` (task L16, new in v0.10; re-checked at `982946bf6b` in v0.11, task L17)

**v0.11 (L17, `982946bf6b`).** All five still hold, with the same Lean names on branch `pq-bridge-v11` (head `491356cc15`; files now under `formal/Proofs/lean_vm/`), which builds with no `sorry` and standard axioms only [V: L17 §3, §4]. Changes against v0.10's table below:
- $k_c = 7$ trees, 8 with the IV (O4); shapes are still fixed before each root (`whir.rs:347-350`, `lib.rs:274-293`).
- The public $r_m$ group has 3 calls, with Lean numerator $64L/|E|$ (was 9 calls and $9L/|E|$); the bus fingerprint is one group of 5 calls. Every front group is still at most $2^{-128}$ (`Front/Spec.lean`).
- Grinding: still only 17 bits before each WHIR query message, one per tree; Lean's bound `grindBits ≤ 64` is now `Sound/Moves.lean:807`.
- O3: the IV is unchanged (493,448 Keccak-f calls, measured).

*The rest of this section is v0.10's text, at `bc52cb9742`.*

**Result.** All five obligations hold at `main` (`bc52cb9742`). Their Lean facts exist under the same names on branch `pq-bridge-main`, which builds with no `sorry` [V: names located in the worktree on 2026-12-15; build from `l15-report.md` §5]. One definition simplifies: there is no grind before the first challenge, so $\Pi_1$ has no nonce.

| ID | What it needs | At `main` |
|---|---|---|
| O1 | Plain messages are commitments under $\mathsf{Id} \times \mathsf{MT}$ | Holds. Scalars are now 24 B, and a root is a 32 B digest absorbed as two scalars (`transcript.rs:171-179`). Both are still plain messages or Merkle commitments [V: L15 §1]. |
| O2 | One transcript oracle equals per-group oracles (H1 to H3) | Holds. `fits_leanVmVerifierProgram` (`PQBridge.lean:722`), `same_sizes_same_skeleton` (`:729`), `stream_unique` (`:584`) and `group_start_along` (`:1094`) are present [V]. Every group start has a nonzero rate in all 7 measured runs [V: L15 §1, measured], and Lean tracks `pending ≠ []` at group starts (`Compile/Rom/Final.lean:1070`) [V]. |
| O3 | Statement binding through $\mathrm{IV} = H(\mathsf{tag}\,\|\,\mathsf{bytecode})$ | Unchanged (`bytecode.rs:40-47`; 493,448 Keccak-f calls) [V: L15 §4]. |
| O4 | One shared Merkle oracle; every tree's shape fixed before its root | Holds. Shapes are functions of `(stack_log, log_inv_rate, layout)`, fixed before each root (`whir.rs:247-251`, `lib.rs:273-292`) [V: static, L15 §3]. $k_c = 6$ trees, 7 with the IV. Deeper leaves are now 384 B (3 calls). |
| O5 | The Lean certificate gives CDHZ's relaxed RBR knowledge soundness | Holds with $\kappa^* \le 2^{-128}$. `KState` (`PQBridge.lean:1257`), `kstate_prover_move` (`:1539`), `kstate_group` (`:1608`), `accept_not_doomed_of_not_good` (`:1405`), `D_at_first_commit'` (`:905`), `node_at_C0` (`:1332`) and `no_challenge_C0` (`:1353`) are present [V]. `kstate_group` bounds a group's escape by the certificate's $\varepsilon(h)$, and `anyCert_bound` (`Sound/Statements.lean:532`) gives $2^{-\min(b,64)}\varepsilon(h) \le 2^{-128}$ [V]. |

**Changes inside O5.**
- **$\Pi_1$.** The root's OOD point now takes no grind (`lib.rs:163-165`) [V: L15 §2]. So $\Pi_1$ is the eight announced sizes plus the first commitment $W$, with no nonce, and the first group is the OOD point. v0.5's note about splitting $\Pi_1$ at $W$ (L8 deviation 1) no longer arises.
- **Grinding.** Lemma G is now applied only to the five WHIR query groups, 17 bits each. Their escape bound before grinding is at most $2^{-111}$, so $2^{-128}$ after [V: L15 §2]. Lean's 64-bit grind cap is never reached, since `grindBits ≤ 17` (`Sound/Moves.lean:284`) [V].
- **Merged groups.** Lemma C1 needs every group-start history to end in a nonzero block, which O2's row covers. Main's multi-call groups (L15 §2) are Lean groups with their own bounds. The public $r_m$ group now has 9 calls (error $9L/|E|$), and each bus GKR $y$ shares a group with the next combiner (3 calls, $4L/|E|$) [V: L15 §2].

**Not machine-checked** [I]:
- (shape) at `main` rests on a static check of every read's count;
- the link from `Compile.run` to the sponge model (task L9) is still open, as at `ca09ce81`, and still at `982946bf6b`.

---

## 7. Theorem A_P (QRPM: one two-sided permutation)

### 7.1 Model

$\pi$ is a uniformly random permutation of $\{0,1\}^{1600}$, with quantum access to $\pi$ and $\pi^{-1}$, and $N = 2^{1600}$. The transcript duplex, every Keccak-256 evaluation (Merkle trees and the IV hash), and the verifier all use this one $\pi$. Write $T := t + q_V$.

### 7.2 Why the skeleton's direct proof fails

1. CM26's Lemma 5.2 bounds $\Pr[D_{\text{final}} \in B]$ only for increasing $B$, and the database records no insertion order [V].
2. Merkle soundness depends on order. The oracle committed by a root $r$ is fixed when $r$ is absorbed only if every preimage below $r$ was queried *before* that point; a preimage queried afterwards is a "hit". A set that contains both a leaf pair and its node pair looks the same in either order.
3. The skeleton defined the escape event $B_{FS}$ with oracles "extracted from $D$". Extraction from a set changes as $D$ grows: a hit fills a $\bot$ subtree, which can turn an earlier doomed round into an escaped one. So $B_{FS}$ is not increasing.
4. Making it increasing (by an upward closure over subsets) means taking a union over exponentially many $\bot$-patterns, which destroys the sparsity bound.
5. In the QROM, this is exactly what CDHZ's on-the-fly extraction handles: the $\kappa_{\text{on}}$, $\kappa_{\text{off}}$ and commutation terms. Their constants (80, 160, 240) come from there. Nothing equivalent exists yet for compressed permutation oracles [V: CM26 has none].

Two things survive from the skeleton: the role-free definitions and counting (now Lemma K), and the Grover tightness argument.

### 7.3 Role-free definitions over one permutation

For a state $s$:
- $\mathsf{rate}(s)$ = lanes 0 to 15;
- $\mathsf{cap}(s)$ = lanes 16 to 24 (576 bits);
- $\mathsf{kcap}(s)$ = lanes 17 to 24 (512 bits, the Keccak-256 capacity);
- $\mathsf{dig}(s)$ = lanes 0 to 3 (256 bits).

A database $D$ is an injective partial function on $\{0,1\}^{1600}$.

- **Rooted pairs** $R(D)$: the least subset of $D$ such that $(x,y) \in R(D)$ whenever $\mathsf{kcap}(x) = 0$, or whenever $\mathsf{kcap}(x) = \mathsf{kcap}(y')$ for some $(x',y') \in R(D)$.
  - Every Keccak-256 evaluation is a rooted chain, since it starts from the zero state.
  - Every transcript path is rooted: the seed's input has zero capacity [V at `64f80302`; L13 §1 at `ca09ce81`], and chaining on 576 bits implies chaining on 512.
- **Transcript path** for statement $x$: pairs $(x_1,y_1),\dots,(x_m,y_m) \in D$ where $x_1$ is the seed of $x$, $\mathsf{cap}(x_{j+1}) = \mathsf{cap}(y_j)$, and each rate is a valid encoding (absorbed items, or zero). It decodes to a view: the prover scalars (nonces included) and the group outputs.
- **Digest of a pair**: $\mathsf{dig}(y)$, taken for *every* pair, whatever role it plays.
- **Slots**: the 256-bit values a rooted input carries.
  - A node input carries two Merkle children, in lanes 0 to 3 and 4 to 7.
  - A transcript input carries at most one absorbed root, in lanes 0, 1, 4 and 5 (tags in lanes 3 and 7). Every root starts a block.
  - So $s \le 2$ per input [V: report A6].
  - A root's halves are not contiguous. Comparing a slot with $\mathsf{dig}(y)$ (lanes 0 to 3 of an output) goes through a fixed lane map, which does not change the counting.

**Why one database removes O1, O3, O4 and domain separation [I; this takes effect once Q1 holds].**
- The extractor reads down from a root, and at each step takes the unique rooted pair with the required digest and format. Digests are role-free, so trees, the IV hash and the transcript need no independent oracles.
- Coincidences between transcript calls and Keccak-256 *non-final* calls are harmless [I]. What is possible [V: L13 §3 and §4]:
  - The seed input equals the first permutation input of any message $\mathrm{IV} \| \mathrm{PI} \| 0^{72} \| T$ with $|M| \ge 136$. A 256 B leaf at level 1 or deeper is such a message, fully prover-chosen and untagged.
  - Since overwriting a rate is XOR with a known value, any later duplex call can be replayed as a non-final Keccak-256 block. A 512 B level-0 leaf would replay the seed and the next two duplex calls, but only if `lanes = 64`, since level-0 leaves start with $64 - \texttt{lanes}$ verifier-inserted zero words. Whether `lanes = 64` is reachable is open (L14).
  - A final, padded Keccak-256 call ends its block in byte `0x80` or `0x81`, so its lane 16 differs from every transcript call's unless there is a 512-bit capacity collision. So no digest-producing call coincides with a transcript call.
  - The prover could compute every replayed output itself, so this is not an attack. It is the formal reason the transcript and Keccak-256 are not independent oracles in the real scheme.
- Lean's classical transfer handles exactly this [V: L13 §5]: its simulator answers a fresh forward query at a non-final rooted node from $F$ and a padded one from $H$, under a duplex discipline on the honest calls (`AdmissibleVm`, `Rpm/Duplex.lean:47-48`: every transcript call keeps lanes 16 to 24 of the zero state or of an earlier answer). A quantum Q1 or Q2-P should take the same discipline as a hypothesis [I].
- This corrects the skeleton's Lemma B.3: only digest-producing calls matter, and they are covered without labels.

### 7.4 Lemma K (classical flip probabilities) [proved here]

Fix $D$ with $|D| \le t < N/2$ and put $\nu := N/(N-t)$.

- **K1 (forward, capacity).** For $x \notin \mathrm{dom}(D)$ and $y$ uniform on the unused outputs, $\Pr[\mathsf{kcap}(y) \in \{0\} \cup \mathsf{kcap}(\mathrm{dom}\,D) \cup \mathsf{kcap}(\mathrm{im}\,D)] \le \nu(2t+1)2^{-512}$.
- **K2 (inverse, capacity).** For $y \notin \mathrm{im}(D)$ and $x$ uniform on the unused inputs, $\Pr[\mathsf{kcap}(x) \in \{0\} \cup \mathsf{kcap}(\mathrm{im}\,R(D))] \le \nu(t+1)2^{-512}$. If this event fails, the new pair is unrooted, and it stays unrooted until a forward output hits $\mathsf{kcap}(x)$, which is a K1 event.
- **K3 (forward, digest).** For a rooted fresh $x$, $\Pr[\mathsf{dig}(y) \in \mathsf{dig}(R(D)) \cup \mathsf{Slot}(D)] \le \nu(1+s)t\,2^{-256} \le 3\nu t\,2^{-256}$, using $s \le 2$.
- **K4 (escape, single-call group).** Suppose $x$ is the continuation of a transcript path whose view, with oracles extracted from the current $D$, is at the start of group $i$ in a doomed IOP' state. By K1, $x$ continues at most one path. Then $\Pr_y[(\tau_i(y), \rho_i(y)) \text{ escapes}] \le \nu\,2^{-b_i}\varepsilon_i \le \nu\varepsilon^*$.
- **K5 (classical multi-call group).** Let group $i$ use $m$ calls ($m \le 45$ at every allowed shape), with links 2 to $m$ having inputs $0^{1024}\|\mathsf{cap}(y_{j-1})$. Then a classical adversary with $q$ queries to $\pi$ and $\pi^{-1}$ completes an escaping, grind-valid chain from a doomed group start, with no earlier K1 or K2 event, with probability at most $q\,(N/(N-q))^m\varepsilon^*$.

*Proof.*
- **K1 to K4.** A $w$-bit field of a uniform 1600-bit string hits a fixed set $A$ for at most $|A|\cdot 2^{1600-w}$ strings; dividing by the $N - t$ available values gives $\nu|A|2^{-w}$. For K4, $\tau$ (low bits of lane 2) and $\rho$ (lanes 0 to 1) are disjoint coordinates of $y$, so the escaping set has at most $2^{-b_i}\varepsilon_i N$ elements.
- **K5.** Without capacity events, link $j+1$'s input is determined by $y_j$, and it cannot already be in $D$ (that would be a K1 event on an existing input). So when the first link is queried, the later outputs are fresh values at fixed inputs. The group output is then within a density factor $(N/(N-q))^m$ of uniform, so each first-link query escapes with probability at most that factor times $\varepsilon^*$. A union bound over at most $q$ first links finishes it. ∎

**Sanity check: the classical bound** [I, assembled from K1 to K5 by lazy sampling, in time order]:
$$\Pr[\text{accept} \wedge x \notin L] \le Q\big(\nu^m\varepsilon^* + \nu(1+s)Q\,2^{-256} + \nu(2Q+1)2^{-512}\big), \qquad Q = q + q_V.$$
This has the shape of the EF's classical RPM bound, $(Q+Q_V)\max_i\varepsilon_i 2^{-b_i} + O((Q+Q_V)^2 2^{-256})$. So Lemma K matches the classical proof, and what remains open is only the quantum lifting.

### 7.5 Open lemma Q1 (on-the-fly extraction over a two-sided compressed permutation oracle)

**Q1 [OPEN].** Let $\mathcal O$ be CM26's compressed oracle with forward and inverse queries. The claim is that there are constants $c_1, c_2, c_3, c_4$ such that, for the overwrite duplex and Keccak-256 Merkle trees over the same $\pi$:
- **(a) State restoration.** The error with $t$ queries is at most $c_1(t+k+1)(t+k)\varepsilon^* + c_2(t+k+1)k/2^{r_{\min}} + c_{\text{cap}}T^3/2^{512}$.
- **(b) Online multi-extraction.** Keccak-256 Merkle trees over $\mathcal O$ are multi-extractable in the sense of CDHZ Def. 7.3. The extractor reads the CM26 database, with offline and online errors $c_3 t^3/2^{256}$ and commutation error $c_4 t/2^{256}$.
- **(c) Composition.** CDHZ Thm. A.1 and Thm. 11.3 go through with $\mathcal O$ in place of the compressed function oracle.

Lemma K supplies the classical flip probabilities that (a) and (b) would lift.

What is missing is an online-extraction commutator bound for CM26, analogous to Don, Fehr, Majenz and Schaffner's for random functions. CM26's commutator bound for projectors onto increasing properties is the natural starting point [V that it exists; I that it helps].

### 7.6 Open lemma Q2 (multi-call groups in the permutation model)

**Q2.** For groups whose links 2 to $m$ are squeezes keyed by the previous capacity, the state-restoration contribution is $c(t+k+1)(t+k)\varepsilon^*$, independent of $m$ beyond lower-order terms.

**Status in v0.9:** proved in Model II, one random function with forward access, with $t + V_g$ in place of $t + k$ (§7.8, Theorem Q2-II). **Open in the QRPM** (call it Q2-P): the split that makes Model II work does not exist for a permutation (§7.8, last part).

- **Known:** the classical case (K5), and the Model I case (Lemma C1, where later links are independent cells that can be queried in any order).
- **Why it cannot be avoided [V: report B, A5].**
  - Every proof has 39 to 47 multi-call groups. The longest is 38 calls (level-0 queries plus $\lambda_1$), or 45 at rate 1, stack_log 30.
  - The OOD points take stack_log calls (up to 30), and the bus fingerprint and ring map take 17 each.
  - The bus fingerprint group is the one that attains $\varepsilon^* = 2^{-125}$ exactly, so even the leading term of the bound comes from a multi-call group.
  - A QRPM theorem restricted to single-call groups would therefore say nothing about leanVM's leading term.
- **Why it is hard in the QRPM:** sparsity is a worst case over databases. A database holding a lucky prefix of a chain has a constant fraction of responses that complete the last link. Naive transition bounds give about $T^2m^2(\varepsilon^*)^{1/m}$ (additive) or $\binom{T}{m}^2\varepsilon^*$ (product), and both are useless at $m \approx 17$ to $45$.
- **Routes:**
  1. *Weighted lifting.* In K5's proof the escape potential is a martingale along links 2 to $m$. The quantum statement needed is a version of CM26 Lemma 5.2 with a potential operator in place of a projector, which grows only on first-link queries.
  2. *Chain merging.* Use an oracle that answers a first-link query with the whole chain, and show it is close to the real oracle except for capacity-guess events.
  3. *Split by rate (v0.9, used in §7.8).* Fix the zero-rate half of the oracle. This works for a random function and fails for a permutation.
  4. *Protocol change (not a fix).* Reading the full rate per call, minus the grind lane, gives about 7 elements of $E$ per call instead of 1. That would cut the 38-call query group to about 6 and the 17-call groups to 3. It shortens the chains but does not remove them.

### 7.7 Theorem A_P (conditional statement)

**Theorem A_P [conditional on Q1 and Q2].** If Q1 and Q2 hold with CDHZ's constants, then for every $t$-query adversary with access to $\pi$ and $\pi^{-1}$:
$$\Pr[V^\pi \text{ accepts} \wedge x \notin L] \le \varepsilon_A(t) + \tfrac{32}{3}\,T^3/2^{512} + \frac{120T}{\sqrt{N-T+1}} + \frac{T(T+1)}{N-2T+1}.$$
Here $t$ counts every permutation query, whether used for hashing or for the transcript, and $T = t + q_V$ with $q_V$ in permutation calls. That is about $2^{18.93}$, mostly the IV hash; Lean's RPM transfer allows $13708\cdot 2^{30}$.
- The capacity term lifts K1 and K2's per-query flip bound $3t/2^{512}$ through CM26's constant: $8(\sum_t \sqrt{3t/2^{512}})^2 \le \tfrac{32}{3}T^3/2^{512}$ [I].
- **Numbers [V: script Section 2]:** 58.34 bits with constant 320. With constant 8, 61.00 bits; but no proof supports a constant of 8. The permutation-only terms are $2^{-334.6}$ and $2^{-735}$ at $t = 2^{58}$.

### 7.8 Model II: Q2 for one random function (Theorem Q2-II) [proved here on paper, new in v0.9; classical lemmas machine-checked, quantum assembly not]

**Model II.** $f$ is a uniformly random function $S \to S$, with $S = \{0,1\}^{1600} = \mathsf{Rate} \times \mathsf{Cap}$ (1024 and 576 bits) and quantum forward queries only. The transcript duplex uses $f$. Keccak-256 is an independent random oracle $H$, as in Model I. This is Lean's `qromSpec S S` and the shape of `q2_duplex_state_restoration_qrom_target` (VCVio PR #1509 at `cc9eba7`).

**The protocol** [V: `DuplexGrindingProtocol` in `DuplexStateRestoration.lean` at `cc9eba7`; it matches leanVM through PQBridge L7]:
- The seed block has nonzero rate.
- Group $i$ absorbs extra blocks (any rates, zero allowed), then a start block with nonzero rate. Then it makes $m_i$ squeeze calls: link 1 is $f$ at the start state, and link $j+1$ is $f$ at $(0, \mathsf{cap}(y_j))$.
- Grinding is checked on $y_1$, and the challenge is extracted from $(y_1, \dots, y_{m_i})$.
- **RBR escape bound:** for every doomed context and move $(m, n)$, the set $B \subseteq S^{m_i}$ of output vectors that pass grinding and escape has density at most $\varepsilon^*$ (`IsRBREscapeBounded`).

**Notation.**
- $\rho := |\mathsf{Cap}| = 2^{576}$ and $\Sigma := |S| = 2^{1600}$.
- $S_0 := \{0\} \times \mathsf{Cap}$ (zero rate) and $S_+ := S \setminus S_0$. Put $g := f|_{S_+}$ and $h := f|_{S_0}$. They are independent uniform functions.
- $F(c) := \mathsf{cap}(h(0,c))$, a uniform random function on $\mathsf{Cap}$.
- $V_g$: the most nonzero-rate calls in one replay (the seed, the starts and the nonzero extra blocks). $V_g \le 1 + k(1 + \texttt{absorbMax})$.
- $L$: a bound on every run of consecutive zero-rate calls in one replay. Lemma D's Claim 2 uses it in the form $m_i - 1 + \texttt{absorbMax} \le L$ for every $i$, as in Lean; any larger $L$ works (review m7).
- $T_L(c) := \{c' : F^j(c') = c \text{ for some } 0 \le j \le L\}$, the depth-$L$ in-tree of $c$. $M_h := \max_c |T_L(c)|$.
- $s_0$: the number of distinct seed capacities. leanVM has $s_0 = 1$, because every seed has capacity 0 [V].
- $\ell$: $\log_2$ of the number of tuples (round, context, move).
- $C$: the constant of CDHZ Cor. 5.6. It is 80, or 24 if the VCVio constant carries over (§6.7).

**Hypothesis (shape)** (found by the Lean check; see Lemma D). For every group $i$ and context, the number of extra blocks does not depend on the move: $|\texttt{absorbGroup}(i, ctx, m, n).1| = |\texttt{absorbGroup}(i, ctx, m', n').1|$ (Lean: `GroupShapeDetermined`). It is L10's property that every shape is fixed by data absorbed before it, so leanVM satisfies it at `ca09ce81` [I]. Without it, a call can be read either as "absorb one more block" or as "a group with one squeeze call, then the next group's first block". In leanVM these are the same permutation call (`absorb` of a fifth scalar and `sample` with four scalars waiting), told apart only by the protocol's shape.

**Theorem Q2-II.** Assume (shape). For every $t$-query adversary in Model II and all $M \ge 1$ and $\lambda \ge 0$, with $T_g := t + V_g$:
$$\varepsilon_{sr} \le C\,(T_g+1)\,T_g\,(\varepsilon^* + \eta) + \frac{(T_g+1)\,V_g}{\Sigma} + p_{\text{tree}} + 2^{-\lambda},$$
$$\eta := \frac{m_{\max}^2 + L(L+1)}{2\rho} + \frac{(T_g(L+2) + s_0 + 1)\,M}{\rho} + M\sqrt{\frac{(\ell + \lambda)\ln 2}{2\rho}} + 2\,p_{\text{tree}}\,M, \qquad p_{\text{tree}} := 2L\rho\,e^{-(M-1)/(L(2L+1))}.$$
- The leading term does not depend on the chain lengths $m_i$: squeeze links are zero-rate calls, so they are not in $V_g$.
- The same proof with CDHZ's relaxed knowledge state in place of "doomed" gives the knowledge form, as Thm. 6.10 does for Thm. 6.9.

**The idea.**
- Squeeze links and zero blocks are exactly the zero-rate calls.
- Hold that half of $f$ fixed, as CDHZ's Lemma 6.7 holds the other rounds' oracles fixed, and compress only the nonzero-rate half $g$.
- Then a group's whole output vector is a function of one compressed value, the output at its start (Lemma A). No partial chain is ever in the compressed database, so the obstacle of §7.6 (a lucky prefix whose completion flips the database) does not arise.
- The price: the challenge distribution now depends on the fixed half $h$. Controlling it for every context at once costs the square-root term in $\eta$ (Lemma C).

**Lemma A (a group is a function of its start)** [V: `duplexChain` unfolds to this]. Given $h$, group $i$'s outputs are
$$\Phi_h(y_1) := \big(y_1,\ h(0,c),\ h(0,F(c)),\ \dots,\ h(0,F^{m_i-2}(c))\big), \qquad c = \mathsf{cap}(y_1),\ y_1 = g(\text{start}),$$
and the next capacity is $F^{m_i-1}(c)$.

**Lemma B (in-trees)** [proved here]. For every $L \ge 1$ and $M$, $\Pr_h[M_h > M] \le p_{\text{tree}}$.

*Proof.*
- Fix $c$ and explore backwards: $G_0 = \{c\}$, and $G_{j+1}$ is the set of unexplored points that $F$ maps into $G_j$. Then $T_L(c) = \bigcup_{j \le L} G_j$.
- Given the exploration so far, each unexplored point maps uniformly into $\mathsf{Cap} \setminus G_{\le j-1}$, independently. So $|G_{j+1}|$ is binomial with mean at most $|G_j|$, and $\mathbb E[s^{|G_{j+1}|} \mid \text{past}] \le e^{(s-1)|G_j|}$ for $s \ge 1$.
- Hence $\mathbb E[s^{|G_j|}] \le 1 + u_j$, where $u_0 = s - 1$ and $u_{i+1} = e^{u_i} - 1$. For $u_i \le 1$, $e^{u} - 1 \le u + u^2$, so $1/u_{i+1} \ge 1/u_i - 1$.
- Take $u_0 = 1/(2L)$. Then $1/u_j \ge 2L - j \ge L$ for $j \le L$, so $\mathbb E[(1 + \tfrac{1}{2L})^{|G_j|}] \le 2$, and by Markov $\Pr[|G_j| \ge x] \le 2e^{-x/(2L+1)}$.
- $|T_L(c)| > M$ needs some $j \in [1, L]$ with $|G_j| > (M-1)/L$. A union bound over $j$ and over the $\rho$ points finishes it. ∎

**Lemma C (the induced escape probability)** [proved here; the concentration step uses Combes's Thm. 2.1]. For $B \subseteq S^m$ of density $\beta_B$, put $\beta_h(B) := \Pr_{y \leftarrow S}[\Phi_h(y) \in B]$.
- **(mean)** $\mathbb E_h[\beta_h(B)] \le \beta_B + (m-1)(m-2)/(2\rho)$.
- **(every $B$ at once)** Let $L \ge m - 2$, $M \ge 2 + m^2/\rho$ (review m8 (ii)), and let $\mathcal B$ have at most $2^\ell$ sets. With probability at least $1 - p_{\text{tree}} - 2^{-\lambda}$ over $h$, every $B \in \mathcal B$ has
$$\beta_h(B) \le \beta_B + \frac{m^2}{2\rho} + M\sqrt{\frac{(\ell+\lambda)\ln 2}{2\rho}} + 2\,p_{\text{tree}}\,M.$$

*Proof.*
- **Mean.** Fix $y$ and sample $h$ lazily along the orbit of $c = \mathsf{cap}(y)$. The inputs $(0, F^j(c))$ for $j \le m-2$ are distinct except with probability $\sum_{j < m-1} j/\rho$. When they are distinct, the squeeze vector is uniform and independent of $y$, so $\Phi_h(y)$ is uniform on $S^m$.
- **Bounded differences.** Write $\beta_h(B) = \rho^{-1}\sum_c \varphi_B(c, \Psi_h(c))$, where $\Psi_h(c)$ is the squeeze vector from $c$ and $\varphi_B \in [0,1]$ averages over the rate of $y$. Changing $h$ at one point $c^*$ changes $\Psi_h(c)$ only if $c^*$ is among the first $m-1$ orbit points of $c$. Those $c$ form the first-hitting in-tree of $c^*$, which the change does not alter. So on $\mathcal Y := \{M_h \le M\}$, $|\beta_h(B) - \beta_{h'}(B)| \le (M/\rho)\cdot|\{c^* : h(0,c^*) \ne h'(0,c^*)\}|$. For several points at once: if the first $m-1$ orbit points of $c$ under $h$ avoid the set $\Delta$ of changed points, then $\Psi_h(c) = \Psi_{h'}(c)$. So the affected $c$ lie in $\bigcup_{c^* \in \Delta} T^h_{m-2}(c^*)$, and only $h \in \mathcal Y$ is needed (review m8 (i)).
- **Concentration.** Combes's Thm. 2.1 with $c_i = M/\rho$, $\bar c = M$ and $\sum_i c_i^2 = M^2/\rho$ gives $\Pr[\beta_h(B) - m_B \ge \epsilon] \le p + \exp(-2\rho((\epsilon - pM)^+)^2/M^2)$. Here $p \le p_{\text{tree}}$ by Lemma B, and $m_B = \mathbb E[\beta_h(B) \mid \mathcal Y] \le (\beta_B + m^2/(2\rho))(1 + 2p)$.
- Choose $\epsilon$ so the exponential is $2^{-\ell-\lambda}$, and take a union bound over $\mathcal B$. The event $h \notin \mathcal Y$ is counted once: on $\mathcal Y$ each $\beta_h(B)$ equals its extension $\bar\beta_h(B)$, and the tail of each extension is bounded by McDiarmid's inequality alone [V: Combes's proof, §2.3]. ∎

**Lemma D (the database partition)** [proved here]. Fix $h$. A database $D$ is a partial function on $S_+$.
- A **$D$-valid prefix** is a partial replay (statement and moves) whose nonzero-rate calls, except the last, are all in $\mathrm{dom}\,D$. It is read with $D$'s values, and with $h$ for zero-rate calls. It **ends at** its last nonzero-rate input.
- It is **escaping** if it ends at a start $x \in \mathrm{dom}\,D$ of a doomed context, and $\Phi_h(D(x))$ is in that move's set $B$.
- $D$ is **tangled** if:
  - **(T1)** the $F$-orbit of some output capacity $\mathsf{cap}(D(x))$ repeats within $L$ steps; or
  - **(T2)** $F^a(\mathsf{cap}\,D(x_1)) = F^b(\mathsf{cap}\,D(x_2))$ for some $x_1 \ne x_2$ in $\mathrm{dom}\,D$ and $a, b \le L$; or
  - **(T3)** $F^a(\mathsf{cap}\,D(x_1))$ is a seed capacity for some $x_1$ and $a \le L$.
- $P^{(1)}$ is the set of databases that have an escaping prefix or are tangled, and $P^{(2)}$ is its complement.

**Claims.**
1. $P^{(1)}$ is increasing, so adding an entry never leaves it.
2. If $D$ is not tangled, the protocol satisfies (shape) and $m_i - 1 + \texttt{absorbMax} \le L$ for every $i$, at most one $D$-valid prefix ends at any input $x$. **Without (shape) this is false** (the Lean check found the counterexample below).
3. $I(P_h, q) \le \varepsilon_h + \rho_{\text{cyc}}(h) + (q(L+2) + s_0 + 1)\,M_h/\rho$. Here $\varepsilon_h$ is the largest $\beta_h(B)$ over all (round, doomed context, move), and $\rho_{\text{cyc}}(h)$ is the fraction of $c$ whose orbit repeats within $L$ steps.

*Proof.*
1. Adding an entry keeps every valid prefix valid, and keeps every witness of T1 to T3.
2. Take two distinct prefixes ending at $x$, and compare their last nonzero-rate inputs before $x$.
   - If these are different entries, $\mathsf{cap}(x)$ is reached from both outputs: T2.
   - If they are the same entry with different numbers of zero-rate calls in between: T1.
   - If they are the same entry with the same run: either the prefixes already differ before it (recurse on that entry), or they agree up to it. In the second case (shape) gives the entry the same role in both: the same position among a group's extra blocks, or that group's start. So their blocks up to $x$ agree as parses, and `absorbGroup_injective` and `seedBlock_injective` make them the same prefix.
   - *Counterexample without (shape)* [V: Lean check]: take one squeeze call per group and no zero blocks. Prefix $p$ absorbs extra block $b$, then extra block $r$. Prefix $q$ has $b$ as a group's start, then the next group's first block $r$. Both end at $(r, \mathsf{cap}(D(b)))$, with the same predecessor, the same gap and no tangle, but they are different prefixes.
   - If one prefix reaches its seed while the other still has an earlier input, a seed capacity is reached from an output: T3.
3. Let $D \in P^{(2)}$ with $|D| < q$, let $x \notin \mathrm{dom}\,D$, and add $x \mapsto u$ with $u$ uniform. Then $\mathsf{cap}(u)$ is uniform on $\mathsf{Cap}$, and the set of $c$ whose orbit meets a target set $A$ within $L$ steps has at most $|A|\,M_h$ elements.
   - **A new tangle** needs the orbit of $\mathsf{cap}(u)$ to repeat ($\rho_{\text{cyc}}(h)$), or to meet, within $L$ steps, one of the at most $|D|(L+1)$ capacities $F^b(\mathsf{cap}\,D(x'))$ or one of the $s_0$ seed capacities.
   - **A new escaping prefix** either passes through $x$ and continues into a recorded entry, which needs the orbit of $\mathsf{cap}(u)$ to meet one of the $|D| + 1$ recorded input capacities within $L$ steps; or it ends at $x$. In that case its part before $x$ is a $D$-valid prefix, unique by Claim 2, so it escapes with probability $\beta_h(B) \le \varepsilon_h$. ∎

**Formalization status of Lemmas A to D** [V: Lean, draft PR #1547 to `Verified-zkEVM/VCV-io` (branch `q2-model2-classical` of `aryaethn/VCV-io`, head `0879a5c7`), stacked on PR #1509 at `cc9eba7`; `lean-q2-classical-report.md`, six passes]:
- **Machine-checked, standard axioms only, no `sorry`** (200 theorem and lemma declarations in ten files [V: counted at `0879a5c7`, where none of the ten files contains `sorry`, `admit` or an `axiom`]; `lake build VCVio` passes [V: report]):
  - **Lemma A.** `duplexChain_succ_eq_squeezeVec`, `duplexChain_eq_chainVec`.
  - **Lemma B, in full.** `inTree_tail_target`, with the statement of §7.8. The proof follows the paper: the analytic iteration (B1), the generating-function bound for the backward exploration (B2), and Markov with the union bound (B3). B2 is proved by summing over boxes of functions, which avoids conditional expectations. The only detail the paper left implicit: the bound on the next layer's mean uses $|B| \le |Q|$ (unexplored points against pool of values).
  - **Lemma D, Claims 1 and 2,** under (shape) and the bound on $L$.
  - **Lemma D, Claim 3.** The counting part; the prefix-level step, as a three-way split: an old escaping prefix, a link through $x$ (`mem_prior_imp_badOutputs`), or a $D$-valid prefix ending at $x$ (`Pfx.cases_update`); and the flip statement `flip_imp_escapeAt`.
  - **The bridge to the protocol.** In the replay, group $j$'s challenge is the extraction from `chainVec` of the start's output, and its grinding check reads that output (`replayRoundsAux_succ_eq_chainVec`). So the escape of Lemma D is exactly the event `IsRBREscapeBounded` bounds, with $B$ = `escapeSet` (`escapeAt_iff_mem_escapeSet`).
  - **Lemma C, mean half.** `lemmaC_mean`: $\mathbb E_h[\beta_h(B)] \le \beta_B + (m-1)(m-2)/(2\rho)$, the draft's constant, proved by counting over boxes of functions with no probability library.
  - **McDiarmid's inequality, generic** (`McDiarmid.mcdiarmid`, fourth pass). For $F$ on a finite product with $c$-bounded differences, the fraction of points with $F - \mathrm{avg}\,F \ge \epsilon$ is at most $\exp(-2\epsilon^2/\sum_i c_i^2)$. Hoeffding's lemma is proved on a finite type by elementary calculus, with the exact constant $c^2/8$; the induction runs over boxes, with no measure theory.
  - **Combes's extension, generic** (`McDiarmid.combes`, `combes_union`, fourth pass). If $F$ is $c$-Lipschitz in weighted Hamming distance on $\mathcal Y$ only, with $p = 1 - |\mathcal Y|/|\text{domain}|$, the tail above the mean on $\mathcal Y$ is at most $p + \exp(-2((\epsilon - p\sum_i c_i)^+)^2/\sum_i c_i^2)$. The union form adds $|\mathcal B|$ exponentials and counts $p$ once. The proof is the McShane-Whitney extension, as in Combes's paper.
- **Two refinements the formalization made.**
  - The escape predicate depends on the database, since a group's context is replayed along $D$. It must agree on extensions of $D$ (`EscCoherent`), which `escapeAt_coherent` proves for the escape of §7.8.
  - The case split of Claim 3 needs the escaping prefix's end to be recorded in the new database, as the definition of escaping already says.
  - **Lemma C, concentration half** (fifth and sixth passes). `lemmaC_concentration` states the displayed bound exactly, with $m = n + 1$: hypotheses $L \ge m - 2$, $L \ge 1$, $M \ge 2 + m^2/\rho$, $p_{\text{tree}} \le 1/2$ and $|\mathcal B| \le 2^\ell$; failure at most $p_{\text{tree}} + 2^{-\lambda}$ [V: statement read at `0879a5c7`]. Its pieces: orbit agreement (`orbVec_congr`); bounded differences on $\mathcal Y$ (`betaH_bdd_diff`, the several-points form of Lemma C's proof); the density of $\mathcal Y$'s complement is at most $p_{\text{tree}}$ (`concY_complement_density_le`); the conditional-mean step (`betaH_avgY_le`); and `combes_union_fun`, Combes's union bound indexed by a plain finite set. The fifth pass's timeout came from an unresolved exponent in the family's type, not from the mathematics.
- **Not formalized yet:**
  - **The assembly with Cor. 5.8 and Zhandry's Lemma 5**, the quantum part. It is PR #1509's open target `q2_duplex_state_restoration_target`, left as `sorry` there, together with the commutator bound `perm_commutator_bound_target` and the Merkle targets [V: six `sorry` lines in four files at #1509's head `cc9eba7`; none of PR #1547's files uses them].

**Proof of Theorem Q2-II.**
1. **Fix $h$** and give the adversary $h$ as a fixed function, as in CDHZ's Lemma 6.7. The reduction runs the adversary, then replays its claim: $V_g$ classical queries to $g$, and some to $h$.
2. **Winning implies an escape.** By `initial_doomed` and `accept_not_doomed`, an accepting bad claim leaves doom at some round, with grinding passed there. If every replayed $g$-value is recorded in the final database, that round's prefix is escaping, so $D_{\text{final}} \in P^{(1)}$.
3. **Zhandry's Lemma 5** (§2.3), applied to the reduction, which outputs the claim and its $V_g$ replayed pairs: $\sqrt{\Pr[\text{win} \mid h]} \le \sqrt{\Pr[D_{\text{final}} \in P^{(1)}]} + \sqrt{V_g/\Sigma}$, with $D_{\text{final}}$ measured right after that output [V].
4. **CDHZ Cor. 5.8 with Cor. 5.6:** $\Pr[D_{\text{final}} \in P^{(1)}] \le T_g \cdot C\,I(P_h, T_g)\cdot T_g$.
   - The mass on $g$ is at most $t + V_g = T_g$.
   - One adversary query may split between $g$ and $h$: CDHZ's state-restoration prover may put a superposition of interface indices in its query register (Def. 6.1). Cor. 5.8's proof sums $\|[PU_iP, M]\|^2\,\mathrm{mass}(A, i, j)$ over interfaces $i$ within each step $j$, and the $h$-interface, an emulated fixed function, commutes with $M$ [V: CDHZ pp. 41 and 34].
   - Cor. 5.8's bound comes from Cauchy-Schwarz over the steps $j$ of $a_j := (\sum_i \|[PU_iP, M]\|^2\,\mathrm{mass}(A,i,j))^{1/2}$. Steps that query only $h$ have $a_j = 0$, so $(\sum_j a_j)^2 \le T_g \sum_j a_j^2$, with $T_g$ the number of steps that can touch $g$ [V: CDHZ p. 34].
5. **Combine:** $\Pr[\text{win} \mid h] \le C(T_g+1)T_g\,I(P_h, T_g) + (T_g+1)V_g/\Sigma$, using $(\sqrt a + \sqrt b)^2 \le (1 + 1/T_g)a + (1 + T_g)b$.
6. **Average over $h$.** Off the good event $\mathcal Y \cap \{\text{every extension concentrates}\}$ from Lemma C's proof, bound the probability by 1. This costs $p_{\text{tree}} + 2^{-\lambda}$, since $\mathcal Y$'s complement is counted once (review m8 (iii)). On it, Lemma D(3) and Lemma C bound $I(P_h, T_g)$ by $\varepsilon^* + \eta - L(L+1)/(2\rho) + \rho_{\text{cyc}}(h)$. Finally $\mathbb E[\rho_{\text{cyc}}(h)] \le L(L+1)/(2\rho)$, by the birthday bound on one orbit. ∎

**Theorem Q2-II-K (knowledge form)** [proved here, following CDHZ Thm. 6.10]. Suppose the protocol has relaxed round-by-round knowledge soundness (CDHZ Def. 3.6) with knowledge state $\mathsf{KState}$, extractor $E_{\text{RRBR}}$, and per-group error $\kappa^*$. The escape event is CDHZ's $R_{\text{RRBR}}$: some $w$ with $\mathsf{KState}(tr, E_{\text{RRBR}}(tr\|vr, w)) = 0$ and $\mathsf{KState}(tr\|vr, w) = 1$ (CDHZ pp. 46 to 47; review m11). In this draft's shorthand that is "doomed" read as $\mathsf{KState} = 0$. Q2-II-K is used only through §7.9, where the duplex absorbs roots and scalars and the strings come from extraction. Then Model II state restoration has straight-line knowledge soundness error bounded by the right-hand side of Theorem Q2-II with $\kappa^*$ in place of $\varepsilon^*$, and the extractor of Thm. 6.10: put $w_k := w'$ and run $w_{i-1} \leftarrow E_{\text{RRBR}}(x, (\Pi_1, vr_1, \dots, \Pi_i, vr_i), w_i)$ for $i = k, \dots, 1$, where the $vr_i$ are the challenges the replay derives.
*Proof.*
- If the extracted witness fails while the output relation holds, Def. 3.6 gives a round where $\mathsf{KState}$ goes from 0 to 1, with grinding passed there. This is how Thm. 6.10's proof uses its relation $R_{\text{RRBR}}$ in place of $R_{\text{RBR}}$ [V: CDHZ pp. 46 to 47].
- Steps 1 to 6 above use only two facts about "escaping": it is a classical predicate of the context and the group's outputs, and each move's set $B$ has density at most the per-group error. Both hold for $\mathsf{KState}$.
- So the same partition, with "escaping" read as a $\mathsf{KState}$ flip, gives the bound. ∎
- leanVM's $\mathsf{KState}$ is `KState` in `PQBridge.lean`, and `kstate_group` gives $\kappa^* = 2^{-125}$ per group at `ca09ce81` and $2^{-128}$ at `main` (§6.3, §6.8). In the standalone Model II statement there is no Merkle oracle, so the IOR strings are part of the claim, as in CDHZ's Def. 6.4. Composing with the Merkle oracle is Q2-comp (§7.9).

**Numbers** [V: script v0.9, Section 5]. Parameters:
- $V_g, L \le 2^{13}$ [I: both are below the transcript's share of the measured verifier calls, $499{,}938 - 493{,}448 = 6{,}490$];
- $\ell \le 2^{24}$ [I: transcripts of at most $2^{24}$ bits];
- $m_{\max} = 45$ and $s_0 = 1$ [V];
- $M = 2^{40}$ and $\lambda = 576$ (free choices).

Results:
- At $t = 2^{58}$ with $C = 80$:
  - leading term $2^{-2.68}$;
  - concentration $2^{-114.4}$, the largest lower-order term;
  - links and tangles $2^{-342.7}$;
  - cycles $2^{-428.7}$;
  - everything else $2^{-576}$ or smaller.
- On its own, Theorem Q2-II stays $\le 1/2$ up to $t = 2^{58.84}$ ($C = 80$), or $2^{59.71}$ ($C = 24$, provisional). That matches Model I's $\kappa^{sr}$: replacing a prefix oracle per history by one duplex over one function costs nothing visible.
- **Theorem A_II** (v0.9 computed it as CDHZ Thm. 11.3 with Q2-II's knowledge form for $\kappa^{sr}$; that route is superseded by §7.9's direct proof): 58.34 bits at $C = 80$ and 59.21 at $C = 24$ by the v0.9 route. The direct proof gives 59.34 and 60.21 (§7.9).
- **At `bc52cb9742`** [V: script v0.10, Section 5c; parameters `Q2II_MAIN`: $\varepsilon^* = 2^{-128}$, $m_{\max} = 34$, $V_g < 2^{11}$, $L = 2^{13}$, $M = 2^{40}$]: Theorem Q2-II is $\le 1$ up to $2^{60.84}$ ($2^{61.71}$ with $C = 24$), and its lower-order terms are $2^{-114.4}$ at $t = 2^{58}$.
  - The true longest zero-rate run at `bc52cb9742` is 33 ($m_{\max} - 1$; 32 at `982946bf6b`), since every absorbing call carries a tagged scalar. But Lemma D's hypothesis $m_i - 1 + \texttt{absorbMax} \le L$ needs a bound on all blocks per group, so the script takes $L = 2^{13}$, above the transcript's call count. With $M = 2^{24}$ and $L = 33$ the bound would break for $L$ above about 150 (review m7).
  - Theorem A_II at both `main` pins is in §7.9. At `982946bf6b` ($m_{\max} = 33$) Theorem Q2-II is unchanged [V: script v0.11].

**What this does not give.**
- **The permutation case (Q2-P, open).** In a permutation, the zero-rate inputs' outputs are not independent of the others' (all outputs are distinct), and inverse queries reach both halves. So the split behind Lemma A fails.
- **Composition (§7.9).** Theorem Q2-II is standalone state restoration, like Lean's standalone Q2. CDHZ's Thm. 11.3 does not compose with it as a black box, because its reduction reads the tuple of commitments from each Fiat-Shamir query's input, which a duplex query does not contain. §7.9 proves the composed Theorem A_II directly (independently reviewed).

**Comparison with the Lean target** (`q2_duplex_state_restoration_qrom_target`, `cc9eba7`). Three differences:
1. **Leading term.** Mine is $C(T_g+1)T_g\,\varepsilon^*$ with $T_g = t + V_g$; the target has $c_1(t+k+1)(t+k)$ with a universal $c_1$. The difference is the verifier's own nonzero-rate calls (extra absorb blocks): Cor. 5.8 charges each like an adversary query. Chain lengths still do not enter. For leanVM the two differ by a factor of about $1 + 2^{-44}$.
2. **A square-root term.** The concentration term $C\,T_g^2\,M\sqrt{\ell/\rho}$ is not bounded by $c_3T^3/|\mathsf{Cap}|$ for a universal $c_3$. CMSZ19's indifferentiability bound also has a square-root term, $\sqrt{7q(q+1)^2/2^c}$, so I know of no route to the target's pure $T^3/|\mathsf{Cap}|$ form [I].
3. **Seed capacities.** With an arbitrary `seedBlock`, $s_0$ can be as large as $|\mathsf{Stmt}|$, and then other paths can run into seeds. The target has no hypothesis against this. leanVM has $s_0 = 1$.

**Suggested target change:** leading term $(t + V_g + 1)(t + V_g)$ with $V_g := 1 + k + k\cdot\texttt{absorbMax}$, an extra term $c_4\,T^2 M \sqrt{\ell/|\mathsf{Cap}|}$ plus the in-tree tail, a hypothesis that all seeds share one capacity, and `GroupShapeDetermined` (without it, the counterexample under Lemma D lets two contexts share one start, and the bound needs a union over parses). Or keep the current target as a stronger conjecture.

**Where Model II sits (from L13)** [V: L13 §5, quoting `Common/Keccak.lean:20-24`, `Indiff2/Bound.lean:35-44` and `LeanVMRpm.lean:29-40`]:
- Lean's classical proof first applies `keccak256_transfer2`, which moves the event from the random-permutation model to two independent oracles: a random oracle $H$ on messages and a random function $F$ on states, which the duplex calls directly. The cost is $(Q + 13708\cdot 2^{30})^2/2^{508}$. The main bound `soundnessErrorAS` is proved in that two-oracle model.
- That two-oracle model is Model II. Model I, where the transcript is a prefix oracle per history, is one abstraction further.
- So the quantum programme splits more cleanly than in v0.8 [I]:
  - **Model II, Fiat-Shamir part:** Theorem Q2-II, done here.
  - **Model II, composition:** Q2-comp, done on paper in v0.10 (§7.9). Theorem A_II is the quantum counterpart of `soundnessErrorAS`.
  - **QRPM to Model II:** a quantum `keccak256_transfer2` under the same duplex discipline, open. Call it Q-transfer. Quantum indifferentiability results of this kind so far are either blocked (ACMT, PR #760) or loose, so the direct route (Q1 with Q2-P) may still give the better number.

**Why not CMSZ19 (route A of v0.8's plan)** [V: §2.3]:
- Its Thm. 17 needs an injective padding whose last bit is nonzero. leanVM's overwrite duplex has no padding and absorbs zero blocks, so the theorem does not apply as stated.
- Its simulator rebuilds the sponge graph with extra random-oracle queries, which would change the query count fed into Thm. 6.9.
- The split above reaches CDHZ's leading term directly.

### 7.9 Theorem A_II: Q2-II composed with the Merkle part, by a direct proof [proved here on paper, new in v0.10; reviewed by an independent agent on 2026-12-16: no Critical finding, one Major fixed]

**Why CDHZ's Thm. 11.3 cannot be used as a black box** [V: CDHZ pp. 49 to 50 and 82 to 84].
- Thm. 11.3 rests on Lemma 11.6. Its first hybrid, Lemma 11.10, answers every Fiat-Shamir query through Construction 11.9, step 2c. That step applies `MultiExtract` to the tuple of commitments $tic$ held *in the query's input register*. Def. 7.2's $\mathsf{Record}(U)$ is built the same way.
- A duplex query is one 1600-bit state holding at most one root. A reduction cannot recover the earlier roots either. That would mean following the path through earlier starts, whose outputs live in the game's database [I].
- So the proof below does not go through CDHZ's state-restoration game. It bounds the Fiat-Shamir part inside the BCS proof, with one partition over both databases.

**Setting.**
- Model II: the transcript runs on $f = (g, h)$ (§7.8), with $h$ fixed and $g$ compressed (database $D_g$).
- Keccak-256 is one shared compressed oracle $H$ for every Merkle tree and the IV (database $D_{VC}$, as in O3 and O4).
- The IOR has relaxed round-by-round knowledge soundness with knowledge state $\mathsf{KState}$ and per-group error $\kappa^*$ (O5), and satisfies (shape).

**The extractor.** $E(cx, \pi, cw', tr)$:
1. Let $tic$ be the IV commitment and every root in $\pi$, in absorption order.
2. Query $U_{\mathsf{MultiExtract}}$ once on $|tic\rangle$, to get the IOR strings $(\Pi_i)$ (Construction 11.8, steps 4 to 6).
3. Read the challenges $vr_i$ from the verifier's replay trace $tr$: group $i$'s outputs, then the challenge extraction.
4. Run Thm. 6.10's extractor: $w_{i-1} \leftarrow E_{\text{RRBR}}(x, (\Pi_1, vr_1, \dots, \Pi_i, vr_i), w_i)$ for $i = k, \dots, 1$, from $w_k := w'$. Output $w_0$.

Its running time is that of Construction 11.8.

**Hybrids.**
- **$G_0$: the real game.**
  - The prover queries $g$, $h$ and $H$, and may also query $U_{\mathsf{MultiExtract}}$.
  - The verifier replays the duplex and checks the Merkle openings against $H$ ($q_V$ queries). Then $E$ runs, and then the decider checks the two committed relations, querying $H$ again (CDHZ line 5935; review m9).
- **$G_0 \to G_0'$: move $E$'s one $U_{\mathsf{MultiExtract}}$ query before the verifier's $q_V$ Keccak-256 queries** [proved here, from Def. 7.3(2)].
  - Each swap past one Keccak-256 query costs at most $\sqrt{\kappa_{\text{com}}}$ in norm, by Def. 7.3(2) (oracle commutativity).
  - The verifier's duplex calls commute with $U_{\mathsf{MultiExtract}}$ exactly: it acts only on $D_{VC}$ and its own registers, and $O_g$ and $O_h$ never touch $D_{VC}$.
  - So the two final states are within $e := q_V\sqrt{\kappa_{\text{com}}}$. For every $\delta > 0$, $\Pr[G_0] \le (\sqrt{\Pr[G_0']} + e)^2 \le (1+\delta)\Pr[G_0'] + (1 + 1/\delta)\,q_V^2\kappa_{\text{com}}$. Lemma 11.10 charges the same swap $2q_V^2\kappa_{\text{com}}$, which is the case $\delta = 1$.
- **$G_0' \to G_1$: offline extractability, at cost $2\kappa_{\text{offline}}$** (as in Lemma 11.12) [proved here].
  - The verifier checks the opened answers against the extracted strings. The second decider check becomes membership of $(x', y^*, w')$ in $R'$, as in CDHZ's $G_2$ (line 6016).
  - The reduction is Construction 11.13 with its only two Fiat-Shamir steps replaced [V: CDHZ p. 93; steps 2(c) and 6 are the only steps that touch the Fiat-Shamir oracle]. Step 2(c) becomes "answer $f$-queries from a locally held compressed $g$ and the fixed $h$". Step 6 becomes "replay the duplex locally".
  - Def. 7.3(4)'s offline game never sees the Fiat-Shamir oracle. It sees only the commitments, the openings and $H$, so the reduction is a valid adversary for it.
  - No Fiat-Shamir query triggers an extraction now. Construction 11.13's own step-5 extraction (CDHZ line 6857) existed only to feed them, so the reduction needs none: its `MultiExtract` mass is the prover's $w_{\mathsf{MultiExtract}}$ (review m12).
- **$G_1 \to G_2$: extraction correctness, at cost $\kappa_{\text{extract}}$** (Lemma 11.14, the same reduction) [proved here]. The first decider check becomes $(x, y, w) \notin R$, as in CDHZ's $G_3$ (line 6047). That removes the decider's Keccak-256 queries.
- **$G_2 \to G_2'$: drop the Merkle checks $b_{VC}$ from the win condition.** This can only raise the winning probability.
  - It must come after the previous hop, because Lemma 11.14's bound uses $b_{VC} = 1$ (CDHZ line 7100).
  - **In $G_2'$ no Keccak-256 query follows $U_{\mathsf{MultiExtract}}$** (review M1). The prover's queries all come before it, and the verifier's checks and the decider's queries are gone. So the database $E$ extracts from is the final $D_{VC}$.
- **$G_2'$ wins** if the IOR verifier accepts the extracted strings with the replayed challenges and $E$'s witness fails.

**The joint partition.** Fix $h$. For a database pair $(D_g, D_{VC})$:
- For a $D_g$-valid prefix $p$ (§7.8), $tic(p)$ is the IV commitment and the roots absorbed along $p$.
- $p$ is **escaping** if it ends at a recorded start $x$ of group $i$ and the group flips $\mathsf{KState}$ from 0 to 1. The flip is judged with outputs $\Phi_h(D_g(x))$, at the context $p$ determines, with strings $\Pi := \mathsf{MultiExtract}(tic(p), D_{VC})$.
- $P^{(1)}$: $D_g$ is tangled, or some $D_g$-valid prefix is escaping. $P^{(2)}$ is the complement. $P^{(1)}$ grows with $D_g$, but is not monotone in $D_{VC}$.
- **No extraction "at query time" is needed.** The partition always reads the current $D_{VC}$, and every change of extraction, whenever it happens, is a database transition charged as a flip under an $H$-query (Lemma F). The win event of $G_2'$ reads the final $D_{VC}$, which is the one $E$ extracts from.

**Lemma E (blockwise commutator)** [proved here]. Let $M$ be the purified measurement of a partition of pairs $(D_g, D_{VC})$. Both $M$ and $O_g$ (which acts on $D_g$ only) are block diagonal in the basis of $D_{VC}$. So $\|[M, O_g]\|$ is the largest of the blocks' commutators, and Cor. 5.6 in each block gives $\|[M, O_g]\|^2 \le C\max_{D_{VC}} I(P|_{D_{VC}})$. The same holds for $O_H$, with blocks indexed by $D_g$. ∎
- Cor. 5.6 and Cor. 5.8 need no monotonicity. Def. 5.3's instability is a maximum over both parts, and it covers removals and overwrites by the compressed oracle [V: review, against CDHZ Def. 5.3 and Thm. 5.4].
- The prover's own $U_{\mathsf{MultiExtract}}$ queries are diagonal-controlled on $D_{VC}$ and act on other registers, so they commute with $M$ exactly and drop out of Cor. 5.8's count (review m2).

**Lemma F (flip probabilities)**, for databases of size below $q$:
- **(g)** With $D_{VC}$ fixed: $I_g \le \varepsilon_h + \rho_{\text{cyc}}(h) + (q(L+2) + s_0 + 1)M_h/\rho$ [proved here]. This is Lemma D(3) verbatim, with escape read as a $\mathsf{KState}$ flip. In a $D_{VC}$-block the strings are fixed, so each move's set $B$ is a fixed classical set of density at most $\kappa^*$.
- **(H)** With $D_g$ fixed: $I_H \le ((k_c+1)\,|D_g| + 2q)/2^\sigma$, in both directions [proved here, from §6.5 (c); review m1]. An $H$-query moves a pair between the parts only by changing the extraction of a live tuple $tic(p)$.
  - If $D_g$ is tangled, nothing changes.
  - If not, Lemma D(2) allows at most one prefix per recorded start. So there are at most $j \le |D_g|$ live tuples, each with at most $k_c$ Merkle roots plus the IV.
  - Lemma 8.8' (§6.5 (c)) holds for any $j$ fixed tuples. It bounds the probability that a fresh Keccak-256 output changes the extraction of one of them by $(jk_c + 2q)/2^\sigma$ for a Merkle-class query, and by $(j + 2q)/2^\sigma$ for an IV-class query. Both are at most the stated $I_H$.
  - The parse of prefixes can depend on $D_{VC}$ through the bytecode length read from the IV's extraction (§6.5 (j)). But it changes only when the IV's extraction changes, which the IV-class count already charges (review m3) [I].
- **(sub-tuples)** $tic(p)$ is a prefix of the claim's full tuple (absorption order, IV first). $\mathsf{MultiExtract}'$ is prefix-consistent (Def. 7.1(2), §6.5, Def. 7.3'), so $\mathsf{MultiExtract}'(tic(p), D)$ is the restriction of the full tuple's extraction [proved here].

**Proof of Theorem A_II.**
1. **Hybrids:** for every $\delta > 0$, $\Pr[G_0] \le (1+\delta)\big(\Pr[G_2'] + 2\kappa_{\text{offline}} + \kappa_{\text{extract}}\big) + (1+1/\delta)\,q_V^2\kappa_{\text{com}}$.
2. **Winning implies the bad part.** If $G_2'$ wins and the replayed $g$-values are recorded, then $D_{\text{final}} \in P^{(1)}$. By Def. 3.6, a failing extracted witness with an accepting verifier means some group flips $\mathsf{KState}$ at the extracted strings. That group's prefix is $D_g$-valid and escaping, and its strings are read from the final $D_{VC}$, the one $E$ used.
3. **Zhandry, then Cor. 5.8.** Zhandry's Lemma 5 for $g$ ($V_g$ pairs), then Cor. 5.8 with the two interfaces and Lemma E, give
$$\Pr[G_2' \mid h] \le C(q+1)\big[(t+V_g)\,I_g + t\,I_H\big] + \frac{(q+1)V_g}{\Sigma}, \qquad q := t + V_g.$$
   Here $q$ counts the steps that can touch $g$ or $H$ (CDHZ p. 34), and in $G_2'$ only the prover queries $H$.
4. **Average over $h$** as in Theorem Q2-II: $I_g$ becomes $\kappa^* + \eta$, at failure cost $p_{\text{tree}} + 2^{-\lambda}$. The contexts now carry the extracted IOR strings, so $\ell \le 2^{40}$ [I: stacks of at most $2^{30}$ words; even $\ell = 2^{60}$ leaves $\eta$ near $2^{-111}$ (review m10)]. ∎

**Theorem A_II** (knowledge soundness in Model II plus an independent Keccak-256; (shape) assumed). For every $t$-query adversary and every $\delta > 0$,
$$\kappa(t) \le (1+\delta)\Big[C(q+1)\big((t+V_g)(\kappa^* + \eta) + t\,I_H\big) + \frac{(q+1)V_g}{\Sigma} + p_{\text{tree}} + 2^{-\lambda} + 2\kappa_{\text{offline}} + \kappa_{\text{extract}}\Big] + \Big(1+\frac1\delta\Big)q_V^2\kappa_{\text{com}},$$
with $q = t + V_g$ and $I_H = ((k_c+1)(t + V_g) + 2t)/2^\sigma$, where $k_c$ counts Merkle trees (6) and the $+1$ is the IV.
- **The coefficient.** The only lossy step is the one swap in step 1. With $\delta = 2^{-40}$ the leading term is $(1 + 2^{-40})\,C\,t^2\kappa^*$, and the commutation term is $2^{-123.4}$ at $t = 2^{58}$ (review m5).
  - CDHZ's Thm. 11.3 has coefficient 4, because Lemma 11.10 also pays a separate online-extraction hop. Here online extraction sits inside the partition, as the $t\,I_H$ term.
  - The first v0.10 text used $\delta = 1$ (coefficient 2). The headline used Thm. 11.3's 4.
- **The coefficient 4 is not an independent hedge** (review m4). It follows from the bound above, so it rests on the same joint-partition argument.
- The same direct argument in Model I removes Thm. 11.3's factor for Theorem A_I too: §8.3 (new in v0.11), with CDHZ Lemma 6.7's per-round device in place of Lemma D.

**Numbers** [V: script v0.10, Section 5d (6 trees plus the IV), and script v0.11 at `982946bf6b` (7 trees plus the IV); bound $\le 1$ up to]:

| Pin | as proved ($\delta = 2^{-40}$), $C = 80$ | same, $C = 24$ (provisional) | $\delta = 1$, $C = 80$ | Thm. 11.3's coefficients, $C = 80$ |
|---|---|---|---|---|
| leanVM `main` (`982946bf6b`, v0.11) | $2^{60.84}$ | $2^{61.71}$ | $2^{60.34}$ | $2^{59.84}$ |
| leanVM `main` (`bc52cb9742`) | $2^{60.84}$ | $2^{61.71}$ | $2^{60.34}$ | $2^{59.84}$ |
| `ca09ce81` | $2^{59.34}$ | $2^{60.21}$ | $2^{58.84}$ | $2^{58.34}$ |

At `bc52cb9742`, $C = 80$, $\delta = 2^{-40}$ and $t = 2^{58}$:
- leading term $2^{-5.68}$;
- Merkle offline $2^{-71.68}$;
- Merkle flips ($t\,I_H$) $2^{-72.51}$;
- $\eta$ $2^{-106.4}$;
- commutation $2^{-123.4}$;
- everything else below $2^{-200}$.

At `982946bf6b` the same, except Merkle flips $2^{-72.36}$ and commutation $2^{-123.18}$ [V: script v0.11].

As proved, Theorem A_II's leading term equals the standalone Theorem Q2-II's. So composing with the Merkle part costs only the lower-order terms.

**Status and review.**
- **Every step is proved here or [V], except two inferred side points:** $\ell \le 2^{40}$, and the parse dependence on the IV (Lemma F(H)). Neither moves a number.
- **Independent review** (2026-12-16, a separate agent given only this draft, CDHZ's text and the script; report `independent-review-7.8-7.9.md`):
  - no Critical finding;
  - **Major M1:** Keccak-256 queries after the extractor's query (the Merkle checks and the decider). Fixed above by the hop $G_2 \to G_2'$, in the order CDHZ's Lemma 11.14 allows.
  - **Minors m1 to m12:** folded into this section and §7.8, among them m5, the factor $(1+\delta)$.
  - The reviewer re-ran the script, and every number then quoted matched.
- **What it still lacks:**
  - a human reader;
  - a machine check of the quantum steps (the Lean status is in §7.8).

**What it means.**
- Theorem A_II holds in the model of Lean's own `soundnessErrorAS`: a random oracle $H$ and a random function $F$ on states (§7.8, L13).
- So the step from leanVM's classical theorem to a quantum one now hinges only on the transfer from the permutation to $(H, F)$ (Q-transfer). The alternative is the direct permutation route, Q1 with Q2-P.
- Lean's classical proof meets the same composition issue and handles it with a logged permutation transcript (`pathsOf_ideal2`, `Keccak.lean:350`). That has no quantum analogue.

---

## 8. Recursion: Theorems C, C_II and C_I

### 8.1 Theorem C, the union bound (v0.10's §8, updated to fan-out 32 in v0.11; task Rd2 answered from CDHZ)

- The skeleton's depth-free claim is still withdrawn: it used the global increasing property of §7.2.
- **What CDHZ's text says** [V: CDHZ Def. 6.5, Lemma 6.6, Def. 10.3, Thm. 10.6]:
  1. **The Fiat-Shamir part is global.** Thm. 6.9 and Thm. 6.10 go through Lemma 6.6, which bounds the probability that the database contains *any* pair in the escape relation (the relation partition of Def. 6.5), not just the output pair. So a version with many outputs plausibly costs only additive $N_d\,k/2^{r_{\min}}$ terms [I].
  2. **The BCS extraction terms are per output.** Thm. 11.3 bounds one output's extraction failure.
  3. **Recursive extraction is allowed.** Def. 10.3 lets the adversary itself query the extractor's oracle $U_2$. So "$A$, followed by the extractors on the path to a node" is a legitimate adversary, and Thm. 11.3 applies to every node.
  4. **Relativized relations.** CDHZ's relations are deciders that query the oracle, so leanVM's node relation ("each child verifies") is a relativized relation with decider queries $q_D \le 16\,q_V$. These enter only negligible terms.
  5. **CDHZ's composition theorem** (Thm. 10.6) composes two reductions in sequence with a factor 2 on each extraction error. It fits accumulation-style recursion, not leanVM's in-circuit verification, so it is not used here.
- **Theorem C, safe form, in Model I under H_rel:** $\Pr[\text{some node statement false}] \le N_d \cdot \kappa_{KS}(t + d(q_E + q_V))$, with $N_d = (b^{d+1}-1)/(b-1)$ for fan-out $b$. leanVM allows $b = 32$ since #1223 (`MAX_RECURSIONS = 32`, unchanged at `982946bf6b`) [V].
  - Numbers [V: script v0.11, the same at `bc52cb9742` and `982946bf6b`]: 57.32, 54.82 and 52.32 bits at $d = 1, 2, 3$ ($C = 80$); 58.19, 55.68 and 53.18 with the constant 24 (provisional).
  - At the earlier fan-out 16: 57.80, 55.79 and 53.79. At `ca09ce81` (fan-out 16): 56.30, 54.29 and 52.29 [V: script v0.4, Section 1b].
- **A depth-free version** is done on paper in v0.11, in Model II (§8.2, Theorem C_II) and in Model I (§8.3, Theorem C_I). Both run the hybrids once for the whole tree and keep one Fiat-Shamir term. The union bound stays the figure that does not depend on a direct argument.
- **The in-circuit verifier** (task L12). At the statement level, the guest specifies it as the Lean verifier `verifyDeferred`, the specification the native verifier is tested against (`NodeRelation`, `ChildrenProven`, `Security/GuestSoundness.lean:112-123` at `982946bf6b`) [V: L17 §7]. A line-by-line comparison of the guest's tree-shape and sponge code with `whir.rs` and `transcript.rs` is not done [I].
- **H_rel stays an assumption** [I]. CDHZ's deciders query the oracle, but leanVM's IOR relation computes Keccak inside the circuit, and no IOR can query a random oracle. That is the AROM gap. leanVM's own `formal/LIMITATIONS.md` now names "Recursion composes" as one of its two key assumptions: a node verifies its children with the real Keccak, so the tree follows from the random-permutation assumption at every level, not from a theorem [V: L17 §1].
- **No depth counter** at `982946bf6b` either. `NodeStatement` is $\langle$claims, deferredClaim$\rangle$ (`Spec/Guest/Node.lean:63-66`), and the node budget (800,000, #1280) bounds a node's fan-in, not the tree's depth; only the prover checks it [V: L17 §1]. So (depth) stays a hypothesis of Theorems C, C_II and C_I. A depth counter would still be the right fix, also for the termination of the recursive extractor (the EIP-8288 review point).

### 8.2 Theorem C_II: recursion in Model II with one Fiat-Shamir term [proved here on paper, new in v0.11; reviewed by an independent agent on 2026-12-19: no Critical or Major finding]

*Numbers: `theoremC_II_bounds.py`, which reuses `theoremA_bounds_v0.10.py`, at `bc52cb9742`. Script v0.11 shows every crossing below is unchanged at `982946bf6b` (§1).*

**TL;DR**
- Theorem C (§8.1) pays a factor $N_d$ on every term, the Fiat-Shamir term included. At leanVM's fan-out of 32 [V: `MAX_RECURSIONS = 32` since leanVM #1223; unchanged at `982946bf6b`] that costs 2.5, 5.0 and 7.5 bits at depths 1, 2 and 3.
- Running §7.9's hybrids once for the whole tree, instead of once per node, keeps a single Fiat-Shamir term. The node count $N$ then appears only next to $t$ (as $N V_g$), in the per-node Merkle hops, and in one commutation term.
- **Result:** in Model II under H_rel and (depth), the recursive bound stays $\le 1$ up to $2^{60.84}$ queries ($C = 80$) at every depth up to 8 with 32 children per node. That is Theorem A_II's figure for one proof. The union bound gives $2^{53.32}$ at depth 3 ($2^{52.32}$ through Theorem A_I).
- It uses the same two hypotheses as Theorem C (H_rel and a depth bound) and the same inferred side points as Theorem A_II. An independent agent review found no Critical or Major issue (`independent-review-8.2.md`); it has no human reader yet.

**Why the union bound loses, and what §8.1 already noted.**
- Theorem C applies Thm. 11.3 to each node's adversary ("$A$, then the extractors on the path to the node", Def. 10.3) and adds up the results. Each summand carries the full leading term $C\,t^2\kappa^*$.
- §8.1, point 1: the Fiat-Shamir part is global. Lemma 6.6 bounds the probability that the database holds *any* escaping pair. §7.9's bad part $P^{(1)}$ is the same kind of event: it ranges over every $D_g$-valid prefix, of every statement.
- §8.1, point 2: what is per node are the extraction hops. Used as a black box, Thm. 11.3 does not separate them from the Fiat-Shamir part. §7.9's direct proof does, so that is where the bound can be made global.

**Setting and hypotheses.**
- Model II with an independent Keccak-256, as in §7.9:
  - the transcript runs on $f = (g, h)$, with $h$ fixed and $g$ compressed (database $D_g$);
  - one shared compressed oracle $H$ serves every Merkle tree and the IV (database $D_{VC}$).
- **One guest program.** Every node proves the same guest program [V: `AggregateProof.verify` in `formal/Spec/Aggregate.lean` uses `guestBytecode`]. So every node's IOR has the same $\mathsf{KState}$, per-group error $\kappa^* = 2^{-128}$, $V_g$ and $q_V$, and satisfies (shape).
- **H_rel** (as in Theorem C) [I: the AROM gap; leanVM's guest computes Keccak-f in circuit]. A node's relation is relativized: it requires $V^{f,H}(x_c, \pi_c) = 1$ for each child $(x_c, \pi_c)$, plus the node's local conditions. In the tree game below, that bit is $b_c$: it is computed once, in step 2, and the decider reuses it (review m2).
- **(depth)** (as in Theorem C). Every tree the analysis extracts has at most $N$ nodes. For fan-out $b$ and depth $d$, $N \le N_d = (b^{d+1}-1)/(b-1)$.
  - A level counter in the node statement would give this. leanVM has none [V: `NodeStatement` is $\langle$claims, deferredClaim$\rangle$ at `55333f2b` and at `982946bf6b`].
  - The guest caps the fan-out at $b = 32$ [V: `Guest/Limits.lean`; the prover's 200,000 node budget is not checked by the guest].
- **Aggregation is sound classically** [I: leanVM's classical guest statements, not re-checked here]. If every node's witness is in its relation, the root's claims hold.
  - This includes the binding of the node statement's digest: two node statements with one digest would share a seed, and so one proof. In Model II the digest is a Keccak-256 output, and a collision among the adversary's $t$ queries has probability $O(t^3/2^{256})$ (Zhandry's collision bound), about $2^{-76}$ at $t = 2^{60}$ before constants [I].

**The tree game $G_0^T$.** Fix a breadth-first order $u_1, \dots, u_N$ of the nodes, with $u_1$ the root.
1. $A$ runs ($t$ queries) and outputs $(x_{u_1}, \pi_{u_1})$.
2. For $i = 1, \dots, N$:
   - run $V^{f,H}(x_{u_i}, \pi_{u_i}) \to b_{u_i}$;
   - then run §7.9's extractor, $E(u_i) \to w_{u_i}$. The witness $w_{u_i}$ names the children's statements and proofs, which later rounds of step 2 use.
3. The decider checks each $w_u$:
   - its local conditions, and $b_c = 1$ for each child $c$, reusing step 2's bit with no new query;
   - and, as in §7.9, the two committed relations, which queries Keccak-256 again. The $\kappa_{\text{extract}}$ hops below remove these queries.

Two observations:
- **The real event lives in $G_0^T$.** The real game is step 1 plus the root's verifier. Everything after the root's verifier only adds operations at the end, so $\Pr[\text{root accepts} \wedge \text{root statement false}]$ is the same in $G_0^T$.
- **Node failures cover it.** Put $F_u := [\,b_u = 1 \wedge w_u \notin R_u\,]$.
  - Suppose no $F_u$ occurs and the root accepts. A child is reached only through $b_c = 1$, so every extracted node's witness is in its relation.
  - By the soundness of aggregation, the root statement then holds.
  - So $\Pr[\text{win}] \le \Pr[\bigcup_u F_u]$, with all the $F_u$ in one game.

**Hybrids.** These are §7.9's hops, applied once per node, in the order $u_1, \dots, u_N$.
- **$G_0^T \to G_0^{T\prime}$: move each $E(u_i)$ before the $q_V$ Keccak-256 queries of $V(u_i)$.**
  - The move is allowed: $E(u_i)$ needs only the output of $E(\text{parent})$, which comes earlier.
  - The duplex calls of $V(u_i)$ commute with $E(u_i)$ exactly (§7.9).
  - Each swap past one Keccak-256 query costs at most $\sqrt{\kappa_{\text{com}}}$ in norm (Def. 7.3(2)). There are $N q_V$ swaps, so the two final states are within $e := N q_V\sqrt{\kappa_{\text{com}}}$, with $\kappa_{\text{com}}$ taken at the game's total number of Keccak-256 queries.
  - Converting once: $\Pr[G_0^T] \le (1+\delta)\Pr[G_0^{T\prime}] + (1 + 1/\delta)\,N^2 q_V^2\,\kappa_{\text{com}}$.
- **Offline extractability for $u_1, \dots, u_N$, in order, at cost $2\kappa_{\text{offline}}$ each.** For $u_i$, the game up to $V(u_i)$ is §7.9's $G_0'$ for one proof:
  - The adversary is $A$, followed by $E(u_1), \dots, E(u_{i-1})$ and the checks of $u_1, \dots, u_{i-1}$. The challenger's extraction is $E(u_i)$, and the Merkle checks of $V(u_i)$ come after it.
  - The earlier nodes' checks were replaced in earlier hops, so they make no Keccak-256 query. The reduction answers their duplex calls from a locally held compressed $g$ and the fixed $h$, as in §7.9.
  - The earlier $E$'s are $U_{\mathsf{MultiExtract}}$ queries, which Def. 7.3's adversary may make. They add $i - 1$ to its extraction mass.
  - The deciders run only in step 3, so none of them falls before $V(u_i)$.
  - So the reduction is a valid offline adversary that makes $t$ Keccak-256 queries. After the hop, the checks of $V(u_i)$ are checks against the strings of $E(u_i)$.
- **Extraction correctness for $u_1, \dots, u_N$, at cost $\kappa_{\text{extract}}$ each** (Lemma 11.14, with the same reductions). This removes the deciders' Keccak-256 queries, as in §7.9.
- **Drop every $b_{VC}$.** This comes after the $\kappa_{\text{extract}}$ hops, in the order that M1 of the 2026-12-16 review requires.
- **The final game $G_2^{T\prime}$.**
  - No Keccak-256 query follows $A$, so every $E(u_i)$ reads $A$'s final $D_{VC}$, which is also the game's final $D_{VC}$.
  - The game is won if, at some node, the IOR verifier accepts the extracted strings with that node's replayed challenges and the extracted witness fails.

**Winning implies the one bad part.**
- Suppose $G_2^{T\prime}$ is won at node $u$ and every replayed $g$-value is recorded. By Def. 3.6, some group of $u$'s replay flips $\mathsf{KState}$ at the strings extracted from the final $D_{VC}$.
- That group's prefix is $D_g$-valid and escaping, so $(D_g, D_{VC})_{\text{final}} \in P^{(1)}$, §7.9's partition.
- The event is the same for every $u$, because $P^{(1)}$ ranges over all prefixes of all statements.
- **Lemma D(2) holds across statements** [V: Lean, #1547 at `0879a5c`; review m1]. Its proof compares two prefixes of possibly different statements.
  - `seedBlock_injective` is `Function.Injective seedBlock` over all of `Stmt` (`DuplexStateRestoration.lean`, #1509 at `cc9eba7`). The seed case of the uniqueness proof uses it to equate the two statements (`DuplexSplitDatabase.lean:1043`).
  - `absorbGroup_injective` is per context, which is all the proof needs: `eqv_of_predRel` uses it only after the two predecessors are shown equal, statement included.
- **Lemma F(H)** counts live tuples by recorded starts, not by statement, so it holds as stated. Every seed has capacity 0, so $s_0 = 1$ [V].

**Zhandry, then Cor. 5.8.**
- The replays are $N V_g$ classical $g$-queries.
- Zhandry's Lemma 5 with $N V_g$ pairs, then Cor. 5.8 with Lemma E, give
$$\Pr[G_2^{T\prime} \mid h] \le C(q+1)\big[(t + N V_g)\,I_g + t\,I_H\big] + \frac{(q+1)\,N V_g}{\Sigma}, \qquad q := t + N V_g.$$
- Only $A$ queries $H$, so $I_H$ multiplies $t$. The extractions commute with the partition measurement (§7.9; m2 of the 2026-12-16 review).
- Averaging over $h$ works as in §7.9, with $q$ in place of $T_g$ inside $\eta$.

**Theorem C_II** (soundness of a recursive leanVM proof in Model II plus an independent Keccak-256; (shape), H_rel and (depth) assumed). For every $t$-query adversary and every $\delta > 0$:
$$\Pr[\text{root accepts} \wedge \text{root statement false}] \le (1+\delta)\Big[C(q+1)\big((t+NV_g)(\kappa^*+\eta) + t\,I_H\big) + \frac{(q+1)\,NV_g}{\Sigma} + p_{\text{tree}} + 2^{-\lambda} + N\big(2\kappa_{\text{offline}} + \kappa_{\text{extract}}\big)\Big] + \Big(1 + \frac1\delta\Big)N^2q_V^2\,\kappa_{\text{com}},$$
with $q = t + NV_g$ and $I_H = ((k_c+1)\,q + 2t)/2^\sigma$. With $N = 1$ this is exactly Theorem A_II [V: the script checks it].

**Numbers** [V: `theoremC_II_bounds.py` with script v0.10's parameters at `bc52cb9742`, $\delta = 2^{-40}$, fan-out 32]. Each entry is $\log_2$ of the $t$ at which the bound reaches 1.

| $d$ | $N_d$ | C_II, $C = 80$ | C_II, $C = 24$ (provisional) | union with A_II, $C = 80$ | Theorem C (union with A_I), $C = 80$ |
|---|---|---|---|---|---|
| 0 | 1 | 60.84 | 61.71 | 60.84 | 59.84 |
| 1 | 33 | 60.84 | 61.71 | 58.32 | 57.32 |
| 2 | 1,057 | 60.84 | 61.71 | 55.82 | 54.82 |
| 3 | 33,825 | 60.84 | 61.71 | 53.32 | 52.32 |

- **Fan-out 16** gives the same C_II column. The two union columns are then 58.80 / 56.79 / 54.79 and 57.80 / 55.79 / 53.79.
- **The node count shows only when $N V_g$ approaches $t$.** The loss is 0.002 bits at depth 8 ($N V_g = 2^{51}$) and 0.05 bits at depth 9.
- **Terms at $t = 2^{58}$, $d = 3$, $b = 32$, $C = 80$:**
  - leading term $2^{-5.68}$;
  - the $N$ Merkle offline hops $2^{-56.63}$;
  - Merkle flips $2^{-72.51}$;
  - commutation $2^{-93.31}$;
  - $\eta$ $2^{-106.44}$;
  - everything else below $2^{-200}$.
- **At `982946bf6b`** (7 trees, $q_V = 13{,}787$, $k = 850$): the same, except Merkle flips $2^{-72.36}$ and commutation $2^{-93.08}$ [V: script v0.11].

**Status.**
- Proved here on paper, reusing §7.9 step by step.
- **Independent review** (2026-12-19, a separate agent given only this section, §7.8 and §7.9, CDHZ's text and the scripts; report `independent-review-8.2.md`): no Critical or Major finding. Minors m1 to m3 are folded in above. The reviewer re-ran the script, and every quoted number matched.
- **What it still lacks:** a human reader.
- **[I] side points**, beyond Theorem A_II's two ($\ell \le 2^{40}$, and the parse's dependence on the IV):
  - Each offline reduction's Keccak-256 query count is $t$, and its extraction mass grows by at most $N$. The script bounds both by $t$, as in §7.9.
  - The script takes $\kappa_{\text{com}}$ at $t + k + 1 + N q_V$ Keccak-256 queries. That bounds the database at every swap: all swaps happen before step 3, so the deciders' committed-relation queries never enter $\kappa_{\text{com}}$, and the $\kappa_{\text{extract}}$ hops remove them before $G_2^{T\prime}$ (review m2).
  - $\ell$ counts (round, context, move) tuples over all statements, so it already covers every node. Counting per node instead gives $\ell + \log_2 N$, which moves nothing: at $d = 3$, $b = 32$ the bound stays at $2^{60.84}$ for $\ell$ up to $2^{80}$ [V: script, Section 5; review m3].
- **Hypotheses shared with Theorem C:** H_rel and (depth). Theorem C_II needs (depth) only to bound $N$, and loses less than 0.01 bits for any $N$ with $N V_g \le 2^{51}$.

**What it does not give.**
- **Model I.** That is §8.3 (Theorem C_I), new in v0.11.
- **The permutation model** (Q-transfer, or Q1 with Q2-P) and **the AROM gap** (H_rel). Both stay open, as they are for Theorem C.

### 8.3 Theorem C_I: recursion in Model I with one Fiat-Shamir term, and a direct Theorem A_I [proved here on paper, new in v0.11; reviewed 2026-12-30, fixes folded in; the returning-prefix restriction, added in the v0.11 merge, checked on 2026-12-31 in `independent-review-v0.11.md` §2]

*Numbers: `theoremC_I_bounds.py`, which reuses `theoremA_bounds_v0.10.py`, at `bc52cb9742`. Script v0.11 shows every crossing is unchanged at `982946bf6b` (§1). The fix check is appended to the review file (commit `f4092fd`). Review: `independent-review-8.3.md` (commit `f6023b8`): no Critical, one Major (M1) and five Minor findings, all folded in below. No crossing moved.*

**TL;DR**
- **§7.9's direct argument also works in Model I,** with CDHZ's own device in place of Lemma D. Each round's oracle is compressed while the other rounds' oracles are held fixed (CDHZ Lemma 6.7), so the escape relation is a fixed relation. Each query's input holds every Merkle root so far, so the strings to judge it by are read from the input. No valid prefixes or tangles are needed. The price is a union over the round oracles, which multiplies only a negligible Merkle term by $V_T$.
- **For one proof (N = 1),** this gives a direct Theorem A_I, with Theorem 11.3's coefficient 4 replaced by $(1+\delta)$. The bound stays $\le 1$ up to $2^{60.84}$ queries at `bc52cb9742` ($C = 80$). That is one bit above Theorem A_I through Theorem 11.3 ($2^{59.84}$). It equals Theorem A_II to two decimals; the formulas differ, but the same leading term dominates both.
- **For a tree,** running the hybrids once for all nodes, as in §8.2, keeps one Fiat-Shamir term. With 32 children per node the bound stays at $2^{60.84}$ at every depth up to 8. Theorem C's union bound gives $2^{52.32}$ at depth 3.
- **The theorem holds for any BCS-compiled IOR in this model.** That includes Everbit (Rei Sanrin's recursive ML-DSA/SLH-DSA prover). At the parameters of its preprint v0.1.1 it would give $2^{90.34}$ for every batch size (the paper's $\le 1/2$ convention), against the paper's $2^{89.34}$ for one proof and $2^{84.84}$ for 512 proofs. That instance is **provisional** until Rei's details confirm the points listed below.
- **Hypotheses** are the same as Theorem C (H_rel and (depth)) and Theorem A_I (O1 to O5), plus (prefix) (§3), which Lean proves for leanVM on the histories this section uses.

**Why a separate proof.**
- §7.9 needed a direct proof because a duplex query does not hold the commitment tuple that CDHZ's Lemma 11.10 reads from each Fiat-Shamir query's input.
- In Model I the tuple is there: group $i$'s query is $T(\mathsf{enc}(x, a_1, \mathsf{root}_1, \nu_1, \dots, a_i, \mathsf{root}_i, \nu_i))$ (§3). So Theorem 11.3 applies as a black box (that is Theorem A_I).
- Against a direct proof, the black box loses only its coefficient 4, because Lemma 11.10 pays a separate online-extraction hop. The direct proof folds online extraction into the partition as the $t\,I_H$ term, exactly as in §7.9.
- It is written out here because §7.9's last bullet left it [I: not written out], and because the tree version needs it.
- **What changes against §7.9:** the input holds the prover messages but not the earlier challenges. So an entry's escape status depends on the outputs at its prefixes, and one joint partition of $D_T$ would meet §7.9's tangle problem (an extension recorded before its prefix). CDHZ avoid this by holding the other rounds' oracles fixed, and so does this section.

**Setting and hypotheses.**
- **Model I** (§3) has two independent random oracles.
  - $T$, the transcript oracle on encoded histories, one call per group (Lemma C1). $\mathsf{enc}$ is injective and determines the round (§3; O2's layout facts H1 to H3 for leanVM). So $T$ splits into independent round oracles $T_1, \dots, T_{V_T}$, as in CDHZ Def. 6.1's $\mathsf{rnd}(i, \cdot)$ (O2). $T_i$'s outputs carry at least $r_{\min}$ bits of challenge.
  - $H$, one shared compressed oracle for every Merkle tree and the IV (database $D_{VC}$; O3, O4).
- **(prefix)** For $j < i$, group $j$'s input $\hat x_j$ is a function of group $i$'s input $\hat x_i$. Here $\hat x_i$ ranges over group-start prefixes (event boundaries) of histories on which the verifier returns. That is a property of $\hat x_i$, the bytecode and the public-input digest; the bytecode enters through the IV's extraction, like the parse, so a change of it is charged as an IV-class flip (§6.5 (j)). This holds when $\mathsf{enc}$ is injective on tuples of every length (decode, truncate, re-encode). For leanVM it is proved in Lean [V: `group_stream_prefix`, `PQBridge.lean:1761`, branch `pq-bridge-v11`; L17 §5]; H3 alone does not give it, against review m2's guess (§3). It is what separates this setting from a transcript that absorbs a running digest of the history.
- **The IOR** has relaxed round-by-round knowledge soundness with knowledge state $\mathsf{KState}$ and per-group error $\kappa^*$, grinding counted by Lemma G (O5 for leanVM).
- **The commitment tuple is in the input:** $tic(\hat x)$, the IV commitment and the roots in $\hat x$ in absorption order, is a function of the query input $\hat x$.
- **For the tree** (as in §8.2):
  - **H_rel** [I: the AROM gap];
  - **(depth)** (as in Theorem C and §8.2): every tree the analysis extracts has at most $N$ nodes, with $N \le N_d = (b^{d+1}-1)/(b-1)$ for fan-out $b$ and depth $d$;
  - **one guest program** for every node [V: `AggregateProof.verify` uses `guestBytecode`], so every node has the same $\mathsf{KState}$, $\kappa^*$, round oracles and $q_V$;
  - **aggregation is sound classically** [I]. This includes the binding of the node statement's digest. In Model I the digest is an $H$-output, and a collision among the adversary's $t$ queries has probability $O(t^3/2^\sigma)$ (Zhandry's collision bound): for leanVM ($\sigma = 256$) about $2^{-76}$ at $t = 2^{60}$ before constants, as in §8.2; for Everbit at its crossing $t = 2^{90}$ it is about $2^{-50}$ ($\sigma = 320$) or $2^{-242}$ ($\sigma = 512$) before constants, so the provisional instance below must add it at $\sigma = 320$ (it does not move the crossing). The theorem does not carry this term.
- **$V_T$** is the number of round oracles, which is the verifier's $T$-calls per proof. For leanVM $V_T = k$ by Lemma C1.

**The extractor** is §7.9's, with the replay over $T$: query $U_{\mathsf{MultiExtract}}$ once on the proof's tuple, read the challenges from the verifier's replay, and run Thm. 6.10's $E_{\text{RRBR}}$ backwards.

**The partitions, one per round.** Fix a round $i$, and hold the other round oracles $T_j$ ($j \ne i$) fixed as functions. For a database pair $(D_i, D_{VC})$, with $D_i$ the compressed database of $T_i$:
- **Escaping entry:** a recorded entry $(\hat x, y) \in D_i$ is escaping if group $i$ flips $\mathsf{KState}$ from 0 to 1 on output $y$. The flip is judged at the partial transcript that $\hat x$ determines: the prover messages in $\hat x$, the earlier challenges $T_j(\hat x_j)$ from the fixed functions at $\hat x$'s prefixes (read off by (prefix)), and the strings $\Pi := \mathsf{MultiExtract}(tic(\hat x), D_{VC})$. The relation ranges over inputs $\hat x$ that are group-start prefixes of a history on which the verifier returns, so (prefix) applies to each of them. Restricting it only shrinks each escape set.
- **The parts:** $P_i^{(1)}$ means some recorded entry is escaping, and $P_i^{(2)}$ is the complement.
- **Fixed within a block:** inside a $D_{VC}$-block the escape set is a fixed relation on pairs $(\hat x, y)$. It depends on no other entry of $D_i$, so $P_i$ is a relation partition (CDHZ Def. 6.5), as in the proof of CDHZ's Lemma 6.7 [V: review, against CDHZ].
- **It covers every statement,** so it is the same event for one proof and for a whole tree: every node's round-$i$ query goes to $T_i$.
- **No query-time extraction,** as in §7.9: every change of extraction is a database transition, charged as a flip under an $H$-query.

**Lemma E** (blockwise commutator) holds as in §7.9 for each round, with $O_{T_i}$ (which acts on $D_i$ only) in place of $O_g$ [V: review].

**Lemma F_I (flip probabilities)**, for round $i$'s game and databases of size at most $q$ [proved here]:
- **(T)** With $D_{VC}$ and the other rounds' oracles fixed: $I_{T_i} \le \kappa^*$. Within a $D_{VC}$-block each input $\hat x$ has a fixed escape set $B(\hat x)$ of outputs. Relaxed round-by-round knowledge soundness, with Lemma G, bounds its density by $\kappa^*$ for any fixed earlier challenges, since the errors are worst case over the transcript. So each move's set is a fixed classical set of density at most $\kappa^*$, as in Lemma F(g) without Lemma D(3)'s tangle and cycle terms.
- **(H)** With $D_i$ fixed: $I_H^{(i)} \le ((k_c+1)\,|D_i| + 2q)/2^\sigma \le (k_c+3)\,q/2^\sigma$, in both directions.
  - An $H$-query moves a pair between the parts only by changing the extraction of a live tuple $tic(\hat x)$, $\hat x \in D_i$. That gives at most $|D_i|$ tuples, each with at most $k_c$ Merkle roots plus the IV. Distinct inputs carry one tuple each, so Lemma D(2) is not needed.
  - Lemma 8.8' (§6.5 (c)) for $j = |D_i|$ fixed tuples gives the first bound, as in Lemma F(H).
  - In round $i$'s game every step may be a $T_i$-query, so $|D_i|$ can reach $q$. That gives the second bound (review M1).
  - The parse can depend on the IV's extraction through the bytecode length (§6.5 (j)). It changes only when that extraction changes, which the IV-class count charges [I, as in §7.9].
- **(sub-tuples)** $tic(\hat x)$ is a prefix of the full tuple, so its extraction is the restriction of the full tuple's (Def. 7.1(2), §6.5, Def. 7.3').

**Proof for one proof (the direct Theorem A_I).**
1. **Hybrids, as in §7.9 verbatim.** $G_0 \to G_0'$ moves $E$'s $U_{\mathsf{MultiExtract}}$ query before the verifier's $q_V$ Keccak-256 queries, at cost $(1+\delta)$ and $(1+1/\delta)q_V^2\kappa_{\text{com}}$; $T$-queries commute with it exactly. Then $G_0' \to G_1 \to G_2 \to G_2'$: offline extractability ($2\kappa_{\text{offline}}$), extraction correctness ($\kappa_{\text{extract}}$), then drop $b_{VC}$, in that order (§7.9; review M1 of the 2026-12-16 review). The offline reduction answers $T$-queries from a $T$ it holds itself, which Def. 7.3(4)'s game never sees. In $G_2'$ no Keccak-256 query follows the extraction.
2. **Winning implies some round's bad part.** A failing extracted witness with an accepting IOR verifier means some group $i$ flips $\mathsf{KState}$ at the strings extracted from the final $D_{VC}$. Its query $\hat x_i$ is the verifier's round-$i$ replay query, recorded in $D_i$ by the next step. Its earlier challenges are the real ones: the replay computes $T_j(\hat x_j)$ with the same fixed functions the relation uses, and by (prefix) the $\hat x_j$ are the proof's own earlier inputs. The accepted proof's run returns, so its inputs are in the relation's range. So $(D_i, D_{VC}) \in P_i^{(1)}$ at the end.
3. **Zhandry, then Cor. 5.8, for each round.** Hold $T_{j \ne i}$ fixed as functions. The round oracles are independent (O2), so the game's distribution is unchanged. Zhandry's Lemma 5 for $T_i$ with its replay pairs, then Cor. 5.8 with the interfaces $T_i$ and $H$ and Lemma E, bound the probability of ending in $P_i^{(1)}$.
   - Cor. 5.8's multiplier is the total step count of the game, $q := t + V_T$ here: the prover's $t$ queries plus the replays. That is CDHZ's own count (CDHZ pp. 33 to 34, and Lemma 6.7's proof).
   - The fixed $T_j$'s unitaries act on the query registers only, never on a database. So they commute exactly with the partition measurement and drop out of Cor. 5.8's sum over oracles, as $U_{FO,j}$ ($j \ne i$) does in Lemma 6.7's proof. The prover's own $U_{\mathsf{MultiExtract}}$ queries commute with it too (§7.9).
   - A quantum query can put mass on several rounds. So $t_i$ is the prover's total query mass on $T_i$ (CDHZ's TotalMass), and $\sum_i t_i \le t$. The bound is linear in the mass, so the expectation over the fixed $T_{j \ne i}$ passes through, as in Lemma 6.6's proof (its $w$) (review m3).
4. **Union over rounds.** By Lemma F_I and Step 3:
$$\Pr[G_2'] \le \sum_i \Big( C(q+1)\big[(t_i + 1)\,\kappa^* + t\,I_H^{(i)}\big] + \frac{q+1}{2^{r_{\min}}} \Big) \le C(q+1)\big[(t+V_T)\,\kappa^* + t\,I_H\big] + \frac{(q+1)V_T}{2^{r_{\min}}},$$
   with $I_H := V_T\,(k_c+3)\,q/2^\sigma$, the sum of the per-round bounds (review M1). Only the prover queries $H$ in $G_2'$, so $I_H$ multiplies $t$. There is no $\eta$, $p_{\text{tree}}$ or $2^{-\lambda}$: $T$ is a full random function, with no zero-rate half to fix.

**The tree.** §8.2's tree game and hybrids carry over unchanged, with $T$ in place of $(g, h)$:
- **One swap** moves all $N$ extractions, each past its own node's $q_V$ Keccak-256 queries, so the norm is at most $N q_V\sqrt{\kappa_{\text{com}}}$.
- **Per-node hops:** offline and extraction-correctness hops in breadth-first order, each reduction a valid offline adversary (§8.2; point (a) of `independent-review-8.2.md`).
- **The decider** reuses each child's bit $b_c$. Its own committed-relation queries come after every swap, and the $\kappa_{\text{extract}}$ hops remove them (m2 of `independent-review-8.2.md`).
- **What Model I does not need:** that review's m1 (cross-statement injectivity for Lemma D(2)) and m3 (the scaling of $\ell$ in $\eta$) do not apply, because Model I has no Lemma D(2) and no $\eta$. So this section needs no cross-statement fact beyond $\mathsf{enc}$'s injectivity.
- **The final game:** no Keccak-256 query follows $A$, and every extraction reads $A$'s final $D_{VC}$. A win at any node puts the final pair in some round's bad part $P_i^{(1)}$.
- **The replays** are $N$ classical queries to each $T_i$, so Step 4 holds with $t_i + N$ in place of $t_i + 1$, $q := t + NV_T$, and $N$ pairs per round in Zhandry's term.

**Theorem C_I** (knowledge soundness of a recursive proof in Model I; O1 to O5, (prefix), H_rel and (depth) assumed). For every $t$-query adversary and every $\delta > 0$:
$$\Pr[\text{root accepts} \wedge \text{root statement false}] \le (1+\delta)\Big[C(q+1)\big((t+NV_T)\,\kappa^* + t\,I_H\big) + \frac{(q+1)\,NV_T}{2^{r_{\min}}} + N\big(2\kappa_{\text{offline}} + \kappa_{\text{extract}}\big)\Big] + \Big(1 + \frac1\delta\Big)N^2q_V^2\,\kappa_{\text{com}},$$
with $q = t + NV_T$ and $I_H = V_T\,(k_c+3)\,q/2^\sigma$.
- **$N = 1$ is the direct Theorem A_I,** a bound on one proof's knowledge-soundness error in Model I.
- **Against Theorem C_II** the differences are all Model I's:
  - no $\eta$, $p_{\text{tree}}$ or $2^{-\lambda}$;
  - the guessing term over $2^{r_{\min}}$ in place of Zhandry's term over $|S|$;
  - the union over rounds, which multiplies $I_H$ by $V_T$.

**Numbers for leanVM** [V: `theoremC_I_bounds.py` with script v0.10's parameters at `bc52cb9742`; $\delta = 2^{-40}$; $\log_2$ of the $t$ at which the bound reaches 1, with $1/2$ in brackets; all reproduced by the review].

One proof:

| | $C = 80$ | $C = 24$ (provisional) |
|---|---|---|
| Theorem A_I, direct (this section) | 60.84 (60.34) | 61.71 (61.21) |
| Theorem A_I, Thm. 11.3 (§6.6) | 59.84 (59.34) | 60.71 (60.21) |
| Theorem A_II, direct (§7.9) | 60.84 (60.34) | 61.71 (61.21) |

The two direct rows are different formulas. They agree to $3.3 \times 10^{-9}$ bits at $t = 2^{40}$ and closer above, because the same $(1+\delta)\,C(q+1)(t+V)\kappa^*$ term dominates both. The script asserts the agreement (below $10^{-6}$ bits at five points, both constants), so a later change to either formula is caught.

The tree, fan-out 32, $C = 80$:

| $d$ | $N_d$ | Theorem C_I | union with direct A_I | Theorem C (union with Thm. 11.3) |
|---|---|---|---|---|
| 0 | 1 | 60.84 | 60.84 | 59.84 |
| 1 | 33 | 60.84 | 58.32 | 57.32 |
| 2 | 1,057 | 60.84 | 55.82 | 54.82 |
| 3 | 33,825 | 60.84 | 53.32 | 52.32 |

- **$C = 24$** (provisional) gives 61.71 at every depth.
- **Fan-out 16** gives the same Theorem C_I column; the Theorem C column is then 57.80 / 55.79 / 53.79.
- **The node count shows only when $NV_T$ approaches $t$:** the loss is 0.001 bits at depth 8 ($NV_T = 2^{49.7}$) and 0.02 bits at depth 9.
- **Robust to the counts:** at depth 3 the figure stays at 60.84 with $V_T = 16k = 12{,}800$ or $2^{16}$, and with the unconditional $k_c = 546$.
- **Terms at $t = 2^{58}$, $C = 80$:**
  - one proof: leading term $2^{-5.68}$, Merkle flips $2^{-62.86}$, Merkle offline $2^{-71.68}$, commutation $2^{-123.40}$, guessing $2^{-124.36}$, the rest below $2^{-200}$;
  - depth 3, fan-out 32: leading term $2^{-5.68}$, $N$ Merkle offline hops $2^{-56.63}$, Merkle flips $2^{-62.86}$, commutation $2^{-93.31}$, guessing $2^{-109.31}$, the rest below $2^{-200}$.
- **At `982946bf6b`** (7 trees, $q_V = 13{,}787$, $k = 850$, $\ell_{\max} = 2^{36}$): the same crossings. Merkle flips $2^{-62.62}$; commutation $2^{-123.18}$ (one proof) and $2^{-93.08}$ (depth 3); guessing $2^{-124.27}$ and $2^{-109.22}$ [V: script v0.11].

**A second instance: Everbit (provisional)** [V: script Section 6, at the parameters of Everbit's preprint v0.1.1, §4.5; I: everything Rei's details must confirm].
- **Parameters used:**
  - $\kappa^* = 2^{-188}$, grinding counted by Lemma G as in its §4.2;
  - $k = V_T = 700$, $q_V = 2^{17}$, $q_\Pi = 1{,}024$, $\ell_{\max} = 2^{34}$, $r_{\min} = 256$, $\sigma = 512$ or $320$;
  - $k_c = 256$, an upper guess;
  - $n_y = 1$, $n'_y = 0$, $q_y = 1$, $q_D = 1$: the base script's defaults (leanVM's IV values), which move only terms below $2^{-200}$;
  - $N = 32, 128, 512$: a binary tree of $2L - 1$ proofs plus one wrap, for $L = 16, 64, 256$ leaves.
- **Result** (Everbit's convention: the largest $t$ with bound $\le 1/2$): $2^{90.34}$ for every batch size, at both $\sigma = 512$ and $320$. The paper's Proposition 7 form (Thm. 11.3 per proof, union over $N$) gives 89.34, 86.84, 85.84 and 84.84 for $N = 1, 32, 128, 512$. So the gain is 1.0 bit for one proof and 5.5 bits for 512 proofs.
- **The Merkle-flip term at $t = 2^{90}$** is $2^{-218.21}$ at $\sigma = 512$ but $2^{-26.21}$ at $\sigma = 320$, for every $N$. So at $\sigma = 320$ it is not negligible in absolute terms, though it stays far below the leading term ($2^{-1.68}$) and does not move the crossing.
- **What Rei's details must confirm** before this instance stands:
  1. **The query inputs.** Every transcript-oracle query's input is an injective encoding of the history so far: each round's plain message and Merkle roots in the clear, not a running digest of them. It also determines its round. This gives (prefix), makes $tic(\hat x)$ a function of the input, and gives the split into round oracles (O1, O2).
  2. **Group collapse.** A round whose randomness takes several draws (the work bits, then the positions) must draw them from inputs fixed by the history with no new prover message between, for example the history plus a counter, with a prefix-free encoding. Then the round is one cell of $T$ (Lemma C1's argument), and $V_T$ counts rounds. Otherwise each draw is its own round oracle, which raises $V_T$, and Lemma G has to be re-checked for work bits and positions drawn from different oracles.
  3. **One program at every node.** The tree uses one $\mathsf{KState}$, $\kappa^*$, $V_T$, $q_V$ and relation for all $N$ nodes. Leaves (signature verification), internal nodes (verifying children) and the wrap may be different programs, and the wrap may be a different proof system. If so: state the bound with the maximum of $(\kappa^*, V_T, q_V)$ over node types, and note that a wrap outside Model I is not covered (then $N = 2L$ overstates what the theorem proves).
  4. **The counts:** $k$, $V_T$, $q_V$ and $k_c$ per node; $n_y$, $q_y$, $n'_y$ for the offline term; and $q_\Pi$, $\ell_{\max}$ and $r_{\min}$, which enter the guessing term and every challenge's floor.
  5. **The relaxed round-by-round knowledge error** $\kappa^* \le 2^{-188}$, with its knowledge state and extractor (Everbit's Proposition 7 assumes it).
  6. **The Merkle shape facts (O4 (j), §6.5).** Each tree's depth and leaf size are fixed by data absorbed before its root, and no tree index enters a hash input, so the shared-oracle constants apply.
  7. **The node count:** the verifier rejects every tree shape other than the pinned one for each size, so $N \le 512$.
  8. **H_rel:** how the in-circuit verifier treats its children (Everbit's A3).
  9. **Aggregation soundness and digest binding,** separate from H_rel, with the $O(t^3/2^\sigma)$ collision term.
  10. **Model I's independence.** Everbit's A1 assumes the transcript hash and the Merkle hash are independent random oracles, although Merkle rows are not prefix-separated from transcript inputs. Theorem C_I inherits that assumption; it does not discharge it.

**Status.**
- Proved here on paper, by §7.9's and §8.2's arguments with Model I's oracle and CDHZ's per-round device.
- **Reviewed by an independent agent** (`independent-review-8.3.md`, 2026-12-30), against CDHZ's Cor. 5.8, Def. 6.1, Def. 6.5 and Lemmas 6.6 to 6.8 with their proofs: no Critical finding.
  - Step 3 (Cor. 5.8 per round, with $T_i$ and $H$ compressed and the other round oracles fixed) is valid [V: review].
  - The one Major (M1, the Merkle-flip sum over rounds) and the five Minors are folded in. M1 moved the Merkle-flip term from $2^{-65.03}$ to $2^{-62.86}$ and no crossing.
- **[I] side points:** those of §7.9 and §8.2 (the parse dependence on the IV; each offline reduction's counts), and one new point. (prefix) for leanVM is now [V] for returning histories (Lean, L17 §5), but the identification of Lean's `histStream` with §3's $\mathsf{enc}$ goes through `stream_from_blocks`, not one theorem [I].

**What it does not give.**
- **The permutation model** (Q-transfer, or Q1 with Q2-P) and **the AROM gap** (H_rel). Both stay open.
- **An independent check on §7.9.** The direct Theorem A_I uses the same method as Theorem A_II. So Theorem A_I through Theorem 11.3 ($2^{59.84}$) remains the only figure that does not rest on a direct argument (§7.9, review m4 of the 2026-12-16 review).

---

## 9. Corollary D (updated in v0.11)

| Statement | Model | Status | Bits (bound $\le 1$, $C = 80$; constant 24 in brackets) |
|---|---|---|---|
| Theorem A_I, Thm. 11.3, at `982946bf6b` | two independent random oracles, quantum access | proved (uses CDHZ); O1 to O5 hold at the pin (§6.8) | **59.8** (60.7) |
| Theorem A_I, direct | same, plus (prefix) | proved here on paper (§8.3); reviewed by an independent agent (2026-12-30; the v0.11 restriction checked 2026-12-31) | **60.8** (61.7) |
| Theorem A_I at `ca09ce81` | same | proved (O1 to O5 done; L9 is formalization only) | 58.3 (59.2) |
| Theorem Q2-II | transcript over one random function, forward quantum access | proved here on paper (§7.8) | $\kappa^{sr} \le 1$ up to $2^{60.84}$ at both `main` pins |
| Theorem A_II | Model II (Lean's two-oracle model) plus an independent Keccak-256 | proved here on paper (§7.9); reviewed by an independent agent | **60.8** at both `main` pins (61.7); 59.3 at `ca09ce81` |
| Theorem A_P | one permutation with quantum two-sided access (QRPM) | target; needs Q1 and Q2 | 58.3 with CDHZ's constants; 61.0 only with constant 8 |
| Theorem C, $d = 1, 2, 3$, $b = 32$ | Model I under H_rel and (depth) | union bound (§8.1) | 57.3 / 54.8 / 52.3 |
| Theorem C_II, $d \le 8$, $b = 32$ | Model II plus Keccak-256, under H_rel and (depth) | proved here on paper (§8.2); reviewed by an independent agent (2026-12-19) | **60.8** (61.7) |
| Theorem C_I, $d \le 8$, $b = 32$ | Model I, under (prefix), H_rel and (depth) | proved here on paper (§8.3); reviewed by an independent agent (2026-12-30; the v0.11 restriction checked 2026-12-31) | **60.8** (61.7) |
| Grover attack | any | attack | ceiling: success 1/2 at $2^{63.65}$ ($2^{62.15}$ at `ca09ce81`) |
| README | "128-bit ROM (64-bit QROM)" | no proof | |

- **What a leanVM issue could say today:**
  - The best proved post-quantum figures are 59.8 bits through CDHZ's Thm. 11.3, in a two-oracle model like step 1 of the Lean proof, and 60.8 bits by direct proofs, in that model and in the model of Lean's `soundnessErrorAS`. The direct proofs are on paper and agent-reviewed, with no human reader yet.
  - Recursion costs nothing at any depth up to 8 with 32 children per node, under H_rel and a bound on the number of nodes (the node statement has no depth counter).
  - Nothing is proved yet in the permutation model.
  - The README's 64 bits is about the attack ceiling ($2^{63.65}$), not a proved number.
- **Context** [V, PR #760]: leanXMSS gets about 59 bits in the QRPM and leanSPHINCS about 52. The proved STARK figure is now above leanXMSS's: by 0.8 bits through Thm. 11.3 (59.84) and by 1.8 bits by the direct proofs (60.84). At `ca09ce81` (58.3) it sat about one bit below.

---

## 10. Open problems

- **OP1 = Q1 + Q2-P:** a tight QRPM bound with knowledge soundness. This is the standalone paper. Q2 in Model II is done (§7.8); Q2-P is its permutation version.
- **Q2-comp, done on paper (§7.9).** Theorem A_II is proved directly, with one partition over both databases, and reviewed by an independent agent. It is the quantum counterpart of Lean's `soundnessErrorAS`. Open: a human reader. The same direct argument for Theorem A_I is done on paper (§8.3, v0.11).
- **Q-transfer:** a quantum version of Lean's `keccak256_transfer2` (random permutation to $H$ plus $F$, under the duplex discipline). With Theorem A_II it is an alternative to Q1 with Q2-P (§7.8).
- **Lean target Q2 (QROM):** as stated, it is stronger than Theorem Q2-II in three places (§7.8). Either adjust it or keep it as a conjecture.
- **OP2:** repair the ACMT route, or prove indifferentiability for a mixed-absorption sponge. This needs a check of whether v0.1's overwrite-sponge (Msponge) bound depends on Lemma 7.6 (task Rd3).
- **OP3 (closed in v0.7):** O4, shared-oracle Merkle multi-extraction in Model I (§6.5, task Rd6). The online error grows by $(k_c+2)/3$; nothing else changes.
- **OP4, done on paper in v0.11:** a global (depth-free) recursion bound, in Model I (§8.3) and Model II (§8.2). Open in the QRPM. H_rel and (depth) remain hypotheses; leanVM has no depth counter.
- **(prefix) beyond returning histories** (Lean `PrefixPartialTarget`, `PQBridge.lean:1776`): not needed by §8.3; optional (task L18).

**Small, immediately useful leanVM contributions found by the code check** [V: report D10, D11, D13]:
- **D10 (spec).** In `doc/leanvm/body/b-polynomial-commitment-scheme.tex:152`, the paragraph "Deployed parameters and grinds" is a LaTeX comment. So the built spec never states the PCS grinds (OOD 15, BATCH 13, FOLD 7, QUERY 17) or the $(J_0+1)L_0$ batching numerator, although section 08 (`08:104`, `08:139`) refers readers to that annex. Fix: uncomment it, after checking it against `whir.rs:25-32` and `search.rs:18-25`.
- **D11 (spec).** Section 08 lists $r_m$ and Keccak's first claim as separate steps, and never says that each GKR combiner directly follows the previous $y$. Lean merges both pairs into single groups (errors $7/|E|$ and $4/|E|$). Fix: one sentence in section 08 stating the merges and their errors.
- **D13 (build).** The workspace needs `cfg_select!`, which Rust 1.88 lacks, and no `rust-toolchain` file pins a version. Fix: add a `rust-toolchain.toml`, or document a minimum Rust version.

---

## 11. Tasks for Claude Code (refreshed after the `ca09ce81` report; v0.11 items first)

**Done in v0.11:**
- **L17** (`l17-report.md`, commit `3fb2de3`): re-pin to `982946bf6b`; O1 to O5 re-checked (§6.8); branch `pq-bridge-v11`; (prefix) for returning histories in Lean (`group_stream_prefix`); `params_v04.py`, `repin_v11_check.py`.
- **L12, statement level** (L17 §7): the guest's in-circuit verifier is specified as the Lean verifier `verifyDeferred`. Open: a line-by-line comparison of the guest's tree-shape and sponge code with `whir.rs` and `transcript.rs`.

**New (optional):**
- **L18:** prove `PrefixPartialTarget` ((prefix) for histories that need not return), and one theorem identifying `histStream` with §3's $\mathsf{enc}$.
- **L19:** measure 4,096 signatures (stack_log 28) on a machine with more memory, to replace the extrapolation of $k$.

**Done:**
- **R1, R2, R3** (report.md, `params_v02.py`, branch `scratch/fs-counters`).
- **Py2:** the toy checks are unchanged and still apply.

**Lean** (in-tree at `ca09ce81`, toolchain v4.36.0):
- **Done** (branch `scratch/pq-bridge`, `PQBridge.lean`, 97 theorems): L2, L3, L4, L6, L7 (over the Lean sponge model) and L8.
- **L1:** Lemma G, abstract (optional).
- **L5:** Lemma C3 at finite size (optional).
- **L9 (formalization only):** the simulation theorem from `Compile.run` to `runHist`: the sponge state, or the log filtered by call site, plus a supply-shifting lemma.

**Code checks:**
- **L10, done** (`l10-report.md`). The results are in §6.5 (j): tree shapes are fixed before each root, the proof has no length fields, and $k_c = 6$ at `ca09ce81` (7 at `982946bf6b`).
- **L11 (sanity, optional).** `Transcript::merkle` skips the root comparison when `checked == false`, which is the unchecked replay (`transcript.rs:118`, `131-134`). Confirm, with file and line, that every public verify entry point accepts only after a pass with `checked == true`.
- **L12 (for Theorem C; statement level done in v0.11, see above).** The recursion guest's verifier (`guests/`, `crates/aggregation`) is a separate implementation. Run L10's checks (a) to (c) on it. `aggregation/src/child.rs:16` calls `verifier::derive_config`, which suggests the same shape source [I].
- **Lean (optional).** The Lean `pairUp` and Rust's `next == index ^ 1` agree on ascending, deduplicated positions. L10 inferred this; it is a small Lean lemma.

- **L15, done** (`l15-report.md`): results in §1, "Pin".
- **L16, done** (§6.8).
- **Py4 (new).** Recompute main's WHIR numerators from `scripts/whir-params/gen.py` and the certificate table (`shapeOK_all`), so that $\varepsilon^*$ is a computed value, not Lean's upper bound $2^{-128}$.
- **L13, done** (`l13-report.md`): results in §7.3 and §7.8. Its seven "not done" items are left open; the only one that matters formally is L14.
- **L14 (optional).** Is `lanes = 64` reachable at level 0, that is, can the announced sizes make `placed` exceed $63/64 \cdot 2^{n}$ (`layout.rs:586`, `597-599`, `lib.rs:266-282`)? It decides whether a level-0 leaf can replay three transcript calls. Formal only; no attack follows either way.
- **L13 task text, as first posed (kept for the record).** In Model I and Model II the transcript and Keccak-256 are separate oracles. In leanVM they share Keccak-f. The seed state (IV in lanes 0 to 3, public input in lanes 4 to 7, zero capacity) can equal the first permutation input of Keccak-256 on a crafted message, for example a 512-byte level-0 leaf. Confirm the byte-to-lane maps of both, whether such a collision is reachable, and how Lean's RPM transfer handles it. This feeds the QRPM composition (§7.3), not Model I or II.

**Python:**
- **Py1:** recompute `theoremA_bounds_v0.7.py` with exact rationals, using `params_v02.py`'s tables.
- **Py3:** count opened positions $q_\Pi$ per proof, to replace the 1024 estimate. It only enters a term of about $2^{-235}$.

**Reading:**
- **Done in v0.4:** Rd1 (§6.6) and Rd2 (§8).
- **Done in v0.7:** Rd6 (§6.5, O4 steps (a) to (j)). It covered CDHZ Lemmas 8.7, 8.8, 9.2, 9.3, 9.5, 9.6, 9.7, 9.10 to 9.14, Thm. 8.4's assembly, Constructions 11.7 to 11.9, 11.11 and 11.13, and Lemmas 11.10, 11.12, 11.14 and 11.15.
- **Rd3:** does ACMT's overwrite-sponge (Msponge) bound use Lemma 7.6?
- **Rd4:** CM26 eq. (84) and its commutator bound.
- **Rd5:** Kim 2026/2135 vs CM26.

**Spec PRs** (§10): D10, D11, D13. These are small, and safe to propose now.

---

## 12. References

- How to Prove Post-Quantum Security for Succinct Non-Interactive Reductions (Chiesa, Di, Hu, Zheng): https://eprint.iacr.org/2025/2166
- Compressed Permutation Oracles Revisited (Carolan, Majenz): https://arxiv.org/abs/2609.28469
- Compressed Permutation Oracles (Carolan): https://eprint.iacr.org/2025/1734
- Improved Soundness for Compressed Permutation Oracles and Tight Quantum Preimage and Collision Bounds for the Sponge (Kim): https://eprint.iacr.org/2026/2135
- Permutation Superposition Oracles for Quantum Query Lower Bounds (Majenz, Malavolta, Walter): https://eprint.iacr.org/2024/1140
- Online-Extractability in the Quantum Random-Oracle Model (Don, Fehr, Majenz, Schaffner): https://eprint.iacr.org/2021/280
- Succinct Arguments in the Quantum Random Oracle Model (Chiesa, Manohar, Spooner): https://eprint.iacr.org/2019/834
- On the Compressed-Oracle Technique, and Post-Quantum Security of Proofs of Sequential Work (Chung, Fehr, Huang, Liao): https://eprint.iacr.org/2020/1305
- The Sponge is Quantum Indifferentiable (Alagic, Carolan, Majenz, Tokat): https://eprint.iacr.org/2025/731
- A Fiat-Shamir Transformation From Duplex Sponges (Chiesa, Orrù): https://eprint.iacr.org/2025/536
- Feistel Tools: Reprogramming and Query-Recording for QRPs: https://eprint.iacr.org/2026/146
- It Takes Two: Proofs of Work for Fiat-Shamir (Bünz, Chen, Guan): https://eprint.iacr.org/2026/2326
- Proof-Carrying Data From Arithmetized Random Oracles: https://eprint.iacr.org/2023/587
- leanVM repository: https://github.com/leanEthereum/leanVM
- leanVM PR #760: https://github.com/leanEthereum/leanVM/pull/760
- EthLib Fiat-Shamir soundness in the RPM (#3206): https://github.com/ethereum/EthLib/issues/3206
- Quantum Lazy Sampling and Game-Playing Proofs for Quantum Indifferentiability (Czajkowski, Majenz, Schaffner, Zur): https://eprint.iacr.org/2019/428
- How to Record Quantum Queries, and Applications to Quantum Indifferentiability (Zhandry): https://eprint.iacr.org/2018/276
- An extension of McDiarmid's inequality (Combes): https://arxiv.org/abs/1511.05240
- VCVio PR #1509 (Lean targets for this draft's open lemmas): https://github.com/Verified-zkEVM/VCVio/pull/1509
- VCVio CommutatorSharp.lean (constant 24): https://github.com/Verified-zkEVM/VCVio/blob/main/VCVio/Quantum/Oracle/Compressed/CommutatorSharp.lean
- VCVio MultiExtractable.lean (CDHZ Merkle multi-extractability): https://github.com/Verified-zkEVM/VCVio/blob/main/VCVio/Quantum/VC/Merkle/MultiExtractable.lean
