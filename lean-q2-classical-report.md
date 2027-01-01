# Lean: the classical parts of Theorem Q2-II (draft v0.9, §7.8) on VCVio PR #1509

Branch [`q2-model2-classical`](https://github.com/aryaethn/VCV-io/tree/q2-model2-classical) of the fork `aryaethn/VCV-io`, commit `4c41093e`, on top of PR #1509 at `cc9eba74`. No PR was opened.

Two new files next to `Quantum/Oracle/Permutation/DuplexStateRestoration.lean`, both registered in `VCVio.lean`:

- `VCVio/Quantum/Oracle/Permutation/DuplexSplit.lean` (438 lines): definitions, Lemma A, absorbing lemmas, counting, Lemma B.
- `VCVio/Quantum/Oracle/Permutation/DuplexSplitDatabase.lean` (1227 lines): prefixes, tangled databases, Lemma D, Claims 1 to 3.

They reuse `DuplexGrindingProtocol`, `duplexChain`, `duplexAbsorbBlocks`, `replayRoundsAux` and the protocol's own fields (`absorbGroup_injective`, `seedBlock_injective`, `startRate_ne_zero`, `absorbGroup_length_le`). Nothing in PR #1509 was changed.

## Result in one paragraph

Lemma A, Lemma D Claims 1 and 2, and the counting part of Claim 3 are proved. Lemma B is stated as `inTree_tail_target` with `sorry`, as agreed. **Claim 2 is false as written in §7.8.** It needs one extra hypothesis on the protocol (a group's number of extra blocks depends only on its index and context). The hypothesis holds for leanVM by the L10 tree-shape analysis (inferred, not machine-checked). Everything else in §7.8's Lemma D went through as written, with the caveats in the last section.

## Setup and build

- **Fork.** `aryaethn/VCV-io` already existed (the upstream repository is `Verified-zkEVM/VCV-io`, with a hyphen). Cloned to `/Users/aria/Desktop/VCVio`, `pull/1509/head` fetched, branch created from it. Toolchain `leanprover/lean4:v4.36.0`.
- **Disk.** The first `lake exe cache get` filled the disk (2.1 GB free, Mathlib needs about 6.7 GB unpacked). I replaced the partial Mathlib build with copy-on-write APFS clones of the builds in `work/leanVM-pq-bridge/formal/lean_vm/.lake/packages/` for `mathlib`, `batteries`, `aesop`, `Qq`, `plausible`, `importGraph`, `proofwidgets`, `LeanSearchClient` and `cslib`. Those are at the same revisions as VCVio's manifest and the same toolchain, so nothing was rebuilt. That tree was only read.
- **Build times.**
  - `lake build VCVio.Quantum.Oracle.Permutation.DuplexStateRestoration` (6902 jobs, everything it imports): **2 min 11 s**.
  - `lake build VCVio.Quantum.Oracle.Permutation.DuplexSplitDatabase` after my files: about 25 s.
  - Full `lake build`, first attempt: stopped by my own disk watchdog at 2279 s with about 9.6k of 9.8k jobs done (free space fell below 1.5 GB). Not a build failure.
  - Full `lake build`, second attempt after disk was freed elsewhere: see the end of this file.
- **Warnings.** The only `sorry` warnings are `inTree_tail_target` (mine, intended) and the two `q2_*_target` theorems of PR #1509. No linter warnings remain in my files.

## Definitions

In `DuplexSplit.lean`, with `split : S ≃ Rate × Cap` and `F = capMap split f`:

| Name | Meaning |
|---|---|
| `zeroRate split` | `{s \| (split s).1 = 0}` |
| `capMap split f c` | `(split (f (split.symm (0, c)))).2` |
| `squeezeVec split f c n : Fin n → Rate × Cap` | `j ↦ split (f (split.symm (0, F^[j] c)))` |
| `inTreeOf F L c`, `inTree split f L c : Finset Cap` | `{c' \| ∃ a ≤ L, F^[a] c' = c}`, and the same for `F = capMap split f` |
| `duplexChainInputs split π m x` | the inputs of the `m` links of `duplexChain` |
| `absorbInputs split π blocks cap` | the inputs of the calls that absorb `blocks` |

In `DuplexSplitDatabase.lean`:

| Name | Meaning |
|---|---|
| `DatabaseLE D D'` | `D'` extends `D` |
| `P.dom D : Finset S` | recorded **nonzero-rate** inputs of `D : S → Option S` |
| `P.outCap D x` | capacity of the recorded output `D x` |
| `P.readOut f D` | `f` on zero-rate inputs, `D` on the others (the `π` the replay runs along) |
| `P.grpBlocks π stmt moves i`, `P.grpCap …`, `P.grpInputs …`, `P.groupsInputs …` | blocks, entry capacity and absorbing calls of group `i`, read off `replayRoundsAux` |
| `P.Pfx` | prefixes: `seed stmt`, or `grp stmt moves j evs` (stmt, moves of the first `j` groups, and a prefix of group `j`'s blocks as events `(z, r)`: `z` zero blocks then a nonzero block `r`) |
| `Pfx.endInput π`, `Pfx.priorInputs π`, `Pfx.Valid f D` | ending input; calls before the end; **D-valid** |
| `P.Tangled f D L` | T1 ∨ T2 ∨ T3 exactly as in §7.8 |
| `P.GroupShapeDetermined` | the extra hypothesis, see Finding 1 |
| `PredRel`, `fullEvs`, `grpStartInput` | scaffolding for the predecessor of a prefix |

A prefix carries the whole `moves` function, but `Pfx.Eqv` (the notion of "same prefix") compares only the statement, the group index, the moves of earlier groups and the event list. A group's own move is read only through the blocks it has produced, as in §7.8.

## Theorems as proved

Hypotheses not repeated: `P : DuplexGrindingProtocol S Rate Cap Stmt k absorbMax`, `f : S → S`, `D : S → Option S`.

**Lemma A** (`DuplexSplit.lean`):
- `duplexChain_succ_eq_squeezeVec`: `duplexChain split f (m+1) x = split (f x) :: List.ofFn (squeezeVec split f (split (f x)).2 m)`.
- `duplexChainInputs_tail_zeroRate`: every link after the first has a zero-rate input. `duplexChainInputs_succ_eq` gives them explicitly as `(0, F^[j] (cap y₁))`.
- `capacity_duplexChain_succ`: for `m ≥ 1` the capacity after the chain is `F^[m] (split (f x)).2` for a chain of `m + 1` links (so `F^[m-1]` for `m` links). `capacity_duplexChain_getElem` states it in the `ys[ys.length - 1]` form `replayRoundsAux` uses, for any `m ≥ 1`.
- `DuplexGrindingProtocol.startInput_rate_ne_zero`, `seedInput_rate_ne_zero`: the first link's and the seed call's input have nonzero rate.

**Counting and Lemma B** (`DuplexSplit.lean`):
- `card_orbitMeets_le`: if every depth-`L` in-tree has at most `M` elements, `|{c | ∃ a ≤ L, F^[a] c ∈ A}| ≤ |A| M`.
- `card_badOutputs_le`: the outputs `u` whose `(split u).2` has that property number at most `|A| M |Rate|`.
- `inTree_tail_target` (**`sorry`**): `|{F : Cap → Cap | ∃ c, M < |inTreeOf F L c|}| / |Cap → Cap| ≤ 2 L |Cap| exp (-(M-1) / (L (2L+1)))` for `L ≥ 1`.

**Lemma D** (`DuplexSplitDatabase.lean`):
- **Claim 1.** `Tangled.mono`, `Pfx.valid_mono` (a `D`-valid prefix is `D'`-valid for every extension `D'` and ends at the same input), `HasEscapingPrefix.mono`, and `tangled_or_escaping_mono`. "Some D-valid prefix ends at a recorded start and satisfies `Esc`" is `HasEscapingPrefix f D Esc` with `Esc : P.Pfx → S → Prop`, the predicate taking the prefix and the recorded output.
- **Claim 2.** `Pfx.eqv_of_endInput_eq`: if `∀ i, chainLen i - 1 + absorbMax ≤ L`, `P.GroupShapeDetermined`, and `¬ P.Tangled f D L`, then two `D`-valid prefixes `p`, `q` with `p.endInput (readOut f D) = q.endInput (readOut f D)` satisfy `p.Eqv q`. The proof is a nested strong induction on (stage, number of events) over the predecessor relation `PredRel`. Its three kinds of predecessor are the previous event of the same group (gap `z`), the start of the previous group (gap `z + (chainLen j - 1)`, by Lemma A) and the seed (gap `z`). Tangling is derived from the three ways two predecessors can disagree: different orbit lengths (T1), different recorded entries (T2), and a seed capacity reached from a recorded output (T3). `absorbGroup_injective` and `seedBlock_injective` give the step where both predecessors agree.
- **Claim 3, counting.** `card_badOutputs_newTargets_le`: for the target set `newTargets f D x L seedCaps = tangleTargets ∪ linkTargets`, `|badOutputs| ≤ (|dom D| (L+2) + |seedCaps| + 1) · M · |Rate|` whenever every depth-`L` in-tree has at most `M` elements. `tangled_update_imp` says that if `¬ Tangled D`, `x ∉ dom D`, `x` has nonzero rate and `D[x ↦ u]` is tangled, then `cap u` is cyclic within `L` steps (T1) or `u ∈ badOutputs … (tangleTargets …)` (T2, T3).

**Axioms.** `#print axioms` on all 99 theorems of both files: 98 depend only on `propext`, `Classical.choice`, `Quot.sound` (some on fewer). The one exception is `inTree_tail_target`, which also depends on `sorryAx`.

## Lemma B: why no proof

I did not attempt it. The paper proof explores the in-tree backwards, layer by layer, and at each step conditions on everything explored so far: the unexplored points then map uniformly into the capacities outside the explored layers, so the next layer's size is binomial with mean at most the current layer's. That is a martingale-style argument over a uniform random function. Mathlib's probability API has no lazy sampling or adapted filtration for a uniform function on a finite type, and the counting form I stated (fraction of `F : Cap → Cap`) would need that conditioning rebuilt by hand. The argument is finite and elementary, so it is doable, but it is a project of its own, not a step.

I re-checked the arithmetic of the draft's proof by hand. With `u₀ = 1/(2L)` and `u_{i+1} = e^{u_i} - 1`, the bound `e^u - 1 ≤ u + u²` for `u ≤ 1` gives `1/u_{i+1} ≥ 1/u_i - 1`, so `u_j ≤ 1/L`. Then `E[(1 + 1/(2L))^{|G_j|}] ≤ 2`, Markov gives `2 e^{-x/(2L+1)}`, and the union bound over `j ≤ L` and `|Cap|` points gives `2 L |Cap| e^{-(M-1)/(L(2L+1))}`. No error found.

## What turned out wrong or underspecified in §7.8

**1. Claim 2 is false as stated; it needs `GroupShapeDetermined` (an error in the draft).** The draft's proof says that in the case "same entry, same run … their blocks up to `x` agree, so `absorbGroup_injective` and `seedBlock_injective` make them the same prefix". The blocks up to `x` can agree while the prefixes differ.

Counterexample, in the model of `DuplexGrindingProtocol` with `chainLen i = 1` and no zero blocks: prefix `p` is a group whose extra blocks end with block `b`, followed by the next extra block `r`. Prefix `q` is a group whose start block is `b`, followed by the next group's first block `r`. After `b`, `p` absorbs `r` into the capacity of the output at `b`. `q` has `chainLen = 1`, so its only link is the call at `b` itself, and it then absorbs `r` into the same capacity. Both end at the same input `(r, cap(D(b)))`, with the same predecessor, the same gap, and no tangle of any kind. They are different prefixes: different group index, different context. More generally, a gap of `chainLen_j - 1 + z'` zero calls equals `z` zero calls whenever the zero blocks match.

In leanVM this is the permutation call that is either "absorb a fifth scalar" or "sample a challenge with four scalars pending", and the calls are identical (`transcript.rs`, `absorb`/`sample`). The ambiguity is real in the call sequence. The replay still knows which one it is, because the group shape is fixed by the statement.

The fix: assume that a group's number of extra blocks depends only on its index and context, `GroupShapeDetermined`: `(absorbGroup i ctx m n).1.length = (absorbGroup i ctx m' n').1.length`. It is the same property as L10's "every tree's shape is a function of data absorbed before it", so [I] it holds for leanVM. Under it, the `same` and `prev` predecessors of two prefixes with equal earlier prefixes cannot disagree, which is `false_of_eqv_fullEvs`. Without it the draft's Claim 3 step "a new escaping prefix ending at `x` is unique, so it escapes with probability `β_h(B) ≤ ε_h`" would need a union over all parses of `x`, not one.

Suggested edit to §7.8: add the hypothesis to Lemma D, state that the extra-block count of a group is a function of `(i, context)`, and cite L10.

**2. `L` is pinned down.** The draft says only "`L` is the longest run of consecutive zero-rate calls". The proof needs `∀ i, chainLen i - 1 + absorbMax ≤ L`, a bound a prefix's gaps meet: the squeeze links of one group plus the zero extra blocks of the next, or the zero extra blocks of one group alone. This is what the draft's `L ≤ max m_i - 1 + absorbMax` says; Lean takes it as a hypothesis.

**3. Zero extra blocks cost bookkeeping, not a hypothesis.** `absorbGroup` allows extra blocks of rate zero. I kept that generality by splitting a group's blocks into events `(z, r)`. The draft's "last nonzero-rate call" is the last event, and the gap `z` counts the zero blocks.

**4. `dom D` must be nonzero-rate.** `P.dom D` is defined as recorded inputs of nonzero rate, so "`D` a finite partial map on nonzero-rate inputs" is built into the type. `S` is a `Fintype`, so no separate finiteness hypothesis is needed.

**5. T3 and `s₀` mean the seed's input capacity.** The seed capacity of statement `s` is `(P.seedBlock s).2`. `Tangled` takes it as `∃ s, (seedBlock s).2 = c`, and the counting lemmas take a `Finset` `seedCaps` that contains all of them (`hseed`), so `s₀ = |seedCaps|`. This agrees with L13: the seed *input* has zero capacity, the post-seed state does not.

**6. Not formalized: the prefix-level step of Claim 3 and the probabilistic parts.**
- §7.8 says "a new escaping prefix either passes through `x` and continues into a recorded entry … or it ends at `x`". I formalized the capacity-level consequence: `linkTargets` is the set of recorded input capacities and `x`'s own, and `newTargets` includes it. I did **not** prove that every new escaping `D[x ↦ u]`-valid prefix that is not `D`-valid produces such a link or ends at `x`. It is a statement about prefixes through `x` and would reuse `PredRel` and `valid_mono`. It is the main missing piece of Claim 3.
- The cycle event `ρ_cyc(h)` and its birthday bound, `ε_h`, `M_h` and the bound `I(P_h, q) ≤ ε_h + ρ_cyc(h) + (q (L+2) + s₀ + 1) M_h / ρ`, Lemma C (the induced escape probability and its concentration), and the final assembly with CDHZ Cor. 5.8 and Zhandry's Lemma 5 are not in these files.
- `Esc` in `HasEscapingPrefix` is abstract. The draft's "ends at a start of a doomed context and `Φ_h(D x) ∈ B`" is not instantiated, in particular "the end is the group's start block" is not encoded.

**7. Unchanged and confirmed.** Lemma A as written in §7.8. The count `|dom D| (L+1) + s₀ + (|dom D| + 1) = |dom D|(L+2) + s₀ + 1` of the targets. T1, T2 and T3 as written. Monotonicity of `P⁽¹⁾`.

## Full build

I did **not** get a completed full `lake build`.

- First attempt: stopped at 2279 s by my disk watchdog (free space under 1.5 GB), at about 9.6k of 9.8k jobs.
- Second attempt (after disk was freed elsewhere): I stopped it myself at 21 min 29 s, at 10,966 of 11,778 jobs, in the `HashSig` and `LatticeCrypto` stage. The job total keeps growing as modules are discovered, the per-module times there were 20 to 60 s each, and it had logged no errors. I did not wait for the rest because it concerns libraries unrelated to this change.
- What was built to completion: everything `DuplexSplit.lean` and `DuplexSplitDatabase.lean` import and the two files themselves (`lake build VCVio.Quantum.Oracle.Permutation.DuplexSplitDatabase`, **2 min 11 s** from a warm Mathlib, about 25 s for my two files after that). `VCVio.lean` also imports both files now; the umbrella itself was not rebuilt.

# Second pass: the prefix-level step, the flip statement, Lemma B, and the stacked PR

Draft PR: <https://github.com/Verified-zkEVM/VCVio/pull/1547> (draft, `aryaethn:q2-model2-classical` into `Verified-zkEVM/VCV-io` main). Branch head `90591ef2`, on PR #1509 at `cc9eba74`.

## Result

- **Part 1 done.** The prefix-level step of Claim 3 and the flip statement are proved (`DuplexSplitFlip.lean`).
- **Part 2 done, with no `sorry`.** B1, B2 and B3 are all proved. `inTree_tail_target` now has a proof, with the statement unchanged.
- **Part 3 done.** `lake build VCVio` passes (10,197 jobs), and the four files have no `sorry` and no warnings. The two `q2_*_target` statements of #1509 are still `sorry`, as before.
- **Axioms.** `Lean.collectAxioms` on all 191 theorems of the four files: only `propext`, `Classical.choice`, `Quot.sound`. None uses `sorryAx`.
- The repo's own checks pass: `check-module-docstrings.py`, `check-expose-boundary.sh`, `check-comment-fences.py`, `check-imports.sh`, `check-doc-names.py`.

## Files

| File | Lines | Content |
|---|---|---|
| `DuplexSplit.lean` | 438 + | Lemma A, now with `chainVec`, `squeezeVec_congr`, `duplexChain_eq_chainVec`; absorbing and counting lemmas |
| `DuplexSplitDatabase.lean` | 1333 | Claims 1 and 2, counting for Claim 3, `Pfx.congr_reading`, `Pfx.valid_of_good`, `PredRel.priorInputs_eq`, `EscCoherent` |
| `DuplexSplitFlip.lean` (new) | 275 | prefix-level step, `EscapeAt`, flip statement |
| `RandomFunctionInTree.lean` (new) | 598 | Lemma B (imports Mathlib only; `inTreeOf` moved here) |

**Deviation: four files, not two.** The repo lints files at 1500 lines and says to split. `DuplexSplitDatabase.lean` would have reached 1541. The PR text says so.

## Part 1: theorems as proved

Hypotheses not repeated: `P : DuplexGrindingProtocol …`, `f : S → S`, `D : S → Option S`, `x ∉ P.dom D`, `(P.split x).1 ≠ 0`, `hL : ∀ i, chainLen i - 1 + absorbMax ≤ L`. Write `D' := Function.update D x (some u)`.

- `Pfx.mem_prior_of_not_valid`: a `D'`-valid prefix that is not `D`-valid has `x ∈ p.priorInputs (readOut f D')`. This is the literal statement you asked for. It rests on `Pfx.valid_of_good`, the converse of Claim 1: a `D'`-valid prefix whose prior inputs are all good for `D` is `D`-valid and ends at the same input.
- `PredRel.priorInputs_eq`: for a predecessor `p'` of `p`, `p.priorInputs = p'.priorInputs ++ p'.endInput :: Z` with `Z` zero-rate. This gives "the next nonzero-rate input after an occurrence".
- `mem_prior_imp_badOutputs`: if the prefix is `D'`-valid, its end is recorded in `D'`, and `x` is among its prior inputs, then `u ∈ badOutputs split f L (linkTargets D x)`. Proof: induction along `PredRel`. If `x` is the end of the predecessor `p'`, then `cap(end p) = F^a (cap u)` with `a ≤ L` (`PredRel.facts`), and `end p ∈ dom D' = insert x (dom D)`, so its capacity is in `linkTargets D x`.
- `Pfx.cases_update`: for a `D'`-valid `p` with `end p ∈ dom D'`, exactly one of three holds.
  - **old:** `p` is `D`-valid, has the same ending input, and the end is recorded in `D`;
  - **(a):** `x ∈ p.priorInputs (readOut f D')` and `u ∈ badOutputs … (linkTargets D x)`;
  - **(b):** `p.Valid f D` and `p.endInput (readOut f D) = x`.
- `EscapeAt f D p u`, with `Pfx.IsGroupStart`: `p` ends at a group's start block (`evsBlocks evs = grpBlocks (readOut f D) …`), the context is doomed, `grindOk` holds on `split u`, and the challenge extracted from `chainVec split f u (chainLen j)` leaves doom. `Pfx.endInput_eq_grpStartInput`, `EscapeAt.isGroupStart`, `escapeAt_coherent`.
- `flip_imp` (general `Esc` with `EscCoherent`) and `flip_imp_escapeAt`. If `¬Tangled D`, `D` has no escaping prefix, and `D'` is tangled or has one, then one of three holds: `CapCyclic f L (cap u)`; `u ∈ badOutputs … (newTargets f D x L seedCaps)`; or there is a `p` with `p.Valid f D`, `p.endInput = x`, `Esc D p u`, and every `D`-valid `q` ending at `x` is `Eqv` to `p`. The uniqueness uses `Pfx.eqv_of_endInput_eq`, so it needs `GroupShapeDetermined` and `¬Tangled D`.

### Where this differs from the request

1. **"p not D-valid" is not quite the right case split.** `Valid` does not look at the ending input. A prefix that ends at `x` and does not read `x` before its end is already `D`-valid. So (b) cannot say "not D-valid"; it says `p.Valid f D`, and `p` is "new" only because `x ∉ dom D` keeps it from being an escaping prefix of `D`. The case split above (old, (a), (b)) is the correct one. `mem_prior_of_not_valid` gives (a) for the literal "not `D`-valid".
2. **A hypothesis is needed: the ending input is recorded in `D'`.** Without it the last call has no capacity constraint. `HasEscapingPrefix` already requires it.
3. **`¬Tangled D` and `(shape)` are not used in the dichotomy.** They are used only for uniqueness in `flip_imp`.
4. **`Esc` now depends on the database.** `HasEscapingPrefix` takes `Esc : (S → Option S) → P.Pfx → S → Prop`. A fixed `Esc : Pfx → S → Prop` cannot hold the escape of §7.8, because the context of a group is replayed along `readOut f D`. The price is `EscCoherent f Esc`: for `DatabaseLE D D'` and `D`-valid `p`, `Esc D p u ↔ Esc D' p u`. `HasEscapingPrefix.mono` and `tangled_or_escaping_mono` take it as a hypothesis, and `escapeAt_coherent` proves it for `EscapeAt` (via `Pfx.congr_reading`, which factors the shared part out of `valid_mono`). The converse direction is what lets `flip_imp` rule out an old escaping prefix.
5. **`linkTargets D x`** has no `f` and `L` arguments, as in the first pass.
6. **Not proved:** that the replay's challenge equals `extractChallenge` of `chainVec` (it is only built into `EscapeAt`). `duplexChain_eq_chainVec` is the ingredient. Lemma C and the final assembly are still not formalized.

## Part 2: Lemma B

`inTree_tail_target` (statement unchanged, now in `RandomFunctionInTree.lean`): for `L ≥ 1`, `|{F | ∃ c, M < |inTreeOf F L c|}| / |Cap → Cap| ≤ 2 L |Cap| exp (-(M-1) / (L (2L+1)))`.

- **B1**, `InTree.iterate_expm1_le`: `expm1^[j] (1/(2L)) ≤ 1/L` for `j ≤ L`. It uses `Real.abs_exp_sub_one_sub_id_le` and the induction `2L - j ≤ 1/u_j`.
- **B2**, `InTree.mgf_bound`. The exploration is a process on states `(B, Q, G)` (unexplored points, pool of values, frontier), with step `G' = {y ∈ B | F y ∈ G}`, giving `(B \ G', Q \ G, G')`. The claim, by induction on the number of steps `i`, is that for every valid state and every box `C` of functions with `C y = Q` on `B`,
  `Σ_{F ∈ piFinset C} (1+u)^{|G_i|} ≤ (1 + expm1^[i] u)^{|G|} · |piFinset C|`.
  The step splits the box by `G'` (`fiber_eq`: each part is again a box with different coordinate sets), applies the induction hypothesis to each part, and sums with `Finset.sum_pow_mul_eq_add_pow`. The bound `(a g + q)^{|B|} ≤ (g+q)^{|B|} exp((a-1) g)` (`binom_exp_bound`) is where `|B| ≤ |Q|` is used. Generalizing over the box is what removes any conditional-expectation or independence lemma.
- **B3**: `layer_inv` and `card_inTreeOf_le` (the layers cover the in-tree: `|T_L| ≤ Σ_{j ≤ L} |G_j|`), `moment_layer` (B2 at the root state), `count_layer_gt` (Markov, with `log(1+1/(2L)) ≥ 1/(2L+1)`), and `InTree.tail_bound` (union over `j ∈ [1, L]` and `c`, plus the case `M = 0`).

The paper proof was right as written; no gap found. One detail the draft leaves implicit: the bound on the next layer's mean needs `|B| ≤ |Q|`, which comes from the invariant `B ⊆ Q \ G`.

## Part 3: the PR

- **Rebase.** `pull/1509/head` was still `cc9eba74`, the base of my branch, so the rebase is a no-op and there are no conflicts.
- **Docstrings.** `GroupShapeDetermined` carries the counterexample (Finding 1 of the first pass) in its docstring; the module docstrings point to the draft's lemma names.
- **Builds.** `lake build` of the four files, then `lake build VCVio` (all 10,197 jobs, exit 0). Only warnings are the pre-existing `sorry`s in #1509 and in other libraries' files.
- **Commits.** `aeab57d7` (Part 1 and Lemma B) and `90591ef2` (docstrings). The first pass's `4c41093e` is included. The PR also contains #1509's commits, as agreed.

## What the draft needs

The "Formalization status of Lemmas A, B and D" paragraph of §7.8 is now out of date: Lemma B is proved, and the prefix-level step and the flip statement are formalized. I did not edit the draft.

# Third pass: the bridge lemma and the mean half of Lemma C

Branch `q2-model2-classical` of `aryaethn/VCV-io`, head `92cee211`, on draft PR #1547 (still a draft; its body now lists both parts). The draft's §7.8 status paragraph was updated to the state after PR #1547 (`fd2699c`); it still lists the bridge lemma as open, and it is now proved (below).

## Result

- **Part 1 (bridge): done.** In `replayRoundsAux`, group `j`'s challenge is `extractChallenge j (chainVec split f u (chainLen j))` with `u = π (grpStartInput π s mv j)`, and its grinding check is `grindOk j _ (split u)`. `EscapeAt` is exactly the event that `IsRBREscapeBounded` bounds, with `ys = chainVec`.
- **Part 2 (Lemma C, mean): done, no `sorry`.** A counting statement over functions, proved by summing over boxes as in B2.
- **Axioms.** `Lean.collectAxioms` over all 223 theorems of the six files: only `propext`, `Classical.choice`, `Quot.sound`; no `sorryAx`.
- **Builds.** `lake build VCVio` passes (10,201 jobs); the repo's docstring, comment-fence, doc-name, expose-boundary and import checks pass.

## Files

| File | Lines | Change |
|---|---|---|
| `DuplexSplitFlip.lean` | 399 | Part 1: bridge section |
| `DuplexSplit.lean` | 443 | `chainVec_zero` |
| `RandomFunctionOrbit.lean` | 464 | Part 2: the count (Mathlib-only imports) |
| `DuplexSplitMean.lean` | 101 | Part 2: the link to `chainVec` |

Commits: `d8e491d6` (Part 1), `92cee211` (Part 2).

## Part 1: theorems as proved

- `stepOfYs_ofFn`, `groupStepFn_eq_chainVec`: `groupStepFn π i ctx cap mn` has next context `extend … (extractChallenge i (chainVec split f (π x₀) (chainLen i)))` and first output `split (π x₀)`, where `x₀` is the start input, when `π = f` on zero-rate inputs. It uses `duplexChain_eq_chainVec` through `stepOfYs_congr`.
- **`replayRoundsAux_succ_eq_chainVec`** (the bridge). For `π = f` on zero-rate inputs, `j + 1 ≤ k`, `i = ⟨j, _⟩`, `u = π (grpStartInput π s mv i)`:
  - `(replayRoundsAux π s mv (j+1) _).1 = extend i (replayRoundsAux π s mv j _).1 (mv i).1 (extractChallenge i (chainVec split f u (chainLen i)))`;
  - `(replayRoundsAux π s mv (j+1) _).2.2 = (replayRoundsAux π s mv j _).2.2 && grindOk i (mv i).2 (split u)`.
- `escapeAt_iff_replay`: for a prefix `grp s mv j evs` that is a group start along `readOut f D`, with `u = readOut f D (grpStartInput …)`, `EscapeAt f D p u` iff the context before group `j` is doomed, `grindOk j (mv j).2 (split u)` holds, and the context after group `j` in the replay is not doomed. This is the statement about the replay.
- `escapeSet i ctx m n` (the filter in the definition of `IsRBREscapeBounded`, as a `Finset`), `mem_escapeSet`, `IsRBREscapeBounded.density_escapeSet` (the bound is a density bound on it), and **`escapeAt_iff_mem_escapeSet`**: `EscapeAt f D (grp s mv j evs) u` iff the prefix is a group start, the context before group `j` is doomed, and `chainVec split f u (chainLen j) ∈ escapeSet j ctx (mv j).1 (mv j).2`. So the set `B` of §7.8 is `escapeSet`, and its density is at most `ε*` by `IsRBREscapeBounded`.

Two remarks.
- The memberships use `chainVec_zero` (`chainVec split f u n ⟨0, _⟩ = split u`), which is what makes "the grinding block `ys 0`" equal to `split u`.
- `IsRBREscapeBounded` bounds the density of `escapeSet` among *uniform* vectors `ys`. The vector `chainVec split f u (chainLen j)` is uniform only on average over `h`. Passing from one to the other is Lemma C (the mean half is below; the concentration half is not formalized).

## Part 2: Lemma C, mean

Statement (`lemmaC_mean`, in `DuplexSplitMean.lean`; generic form `OrbitMean.sum_card_le`). Let `S = Rate × Cap`, `n : ℕ` and `B ⊆ S^{n+1}`. Then
`(Σ_{h : Cap → S} #{y : S | (y, orbVec Prod.snd h y.2 n) ∈ B}) / (|S|^{|Cap|} · |S|) ≤ |B| / |S|^{n+1} + n (n - 1) / (2 |Cap|)`.
With `m = n + 1` this is `β_B + (m-1)(m-2)/(2ρ)`. The left side is `E_h[β_h(B)]`, with `h` the zero-rate half of `f` (`zeroHalf`: `c ↦ split (f (split.symm (0, c)))`). `chainVec_succ_eq_cons` gives `chainVec split f (split.symm y) (n+1) = Fin.cons y (orbVec Prod.snd (zeroHalf split f) y.2 n)`, so the object counted is the group vector of Lemma A.

Proof, by boxes (`RandomFunctionOrbit.lean`):
- `Ev`: the orbit from `c` visits `n` new points, and its vector is in `A`. `count_ev_le`: in any box (`C = univ` off the visited set `T`), the functions with `Ev` are at most `|A| / |S|^n` of the box. Induction on `n`: split the box by the value `v` at `c` (`card_filter_box_eq_sum`, `card_box_update`); each part is a box, the next point is `cap v`, and the sets `A_v = {ψ | cons v ψ ∈ A}` partition `A` (`sum_card_cons`).
- `Coll`: the orbit meets `T` or itself within `n` points. `count_coll_le`: at most `(n(n-1)/2 + (n-1)|T|)/|Cap|` of the box (the code states it with `n+1` points). The step is the same split; the values `v` with `cap v ∈ T ∪ {c}` are a `(|T|+1)/|Cap|` fraction, because each fibre of `Prod.snd` has `|Rate|` elements. At `T = ∅` this is the birthday sum `Σ_{j<n} j / |Cap|`.
- `orbVec_mem_imp`: an orbit vector in `A` is an `Ev` or a `Coll` event. `sum_card_le` adds the two counts and sums over `y`.

No probability library is used. The constant matches the draft's: `(m-1)(m-2)/(2ρ)`.

## McDiarmid in Mathlib

**Not present.** I searched the Mathlib pinned by VCVio (`fc4f59e5`, Lean `v4.36.0`, Nov 2026) and all packages in `.lake/packages` for "McDiarmid", "bounded differences", "Azuma" and "Hoeffding". There is no McDiarmid, and no bounded-differences inequality for functions of independent variables. What exists, all in `Mathlib/Probability/Moments/SubGaussian.lean`:
- `ProbabilityTheory.measure_sum_ge_le_of_iIndepFun`: Hoeffding for a sum of independent sub-Gaussian variables.
- `ProbabilityTheory.hasSubgaussianMGF_of_mem_Icc_of_integral_eq_zero` and `…_of_mem_Icc`: Hoeffding's lemma for a bounded variable.
- `ProbabilityTheory.HasSubgaussianMGF.sum_of_hasCondSubgaussianMGF` and **`ProbabilityTheory.measure_sum_ge_le_of_hasCondSubgaussianMGF`**: the Azuma-Hoeffding inequality for an adapted process with conditionally sub-Gaussian increments, `μ.real {ω | ε ≤ Σ_{i<n} Y i ω} ≤ exp(-ε² / (2 Σ cY i))`.

McDiarmid would follow from the last one with the Doob martingale `E[f | X_1..X_i]`, whose increments are bounded by `c_i` (so conditionally sub-Gaussian via Hoeffding's lemma). That needs conditional expectations on a product space and is not in Mathlib; I did not attempt it. Note the draft's Lemma C uses Combes's version for the *relaxed* case where the bound holds only on an event `𝒴`. That needs the extension argument of §2.3 on top of McDiarmid.

## What the draft needs

- §7.8's "Not formalized yet" list: the bridge lemma is done (`replayRoundsAux_succ_eq_chainVec`, `escapeAt_iff_mem_escapeSet`), and Lemma C's mean is done. What remains of Lemma C is the concentration half. The assembly with Cor. 5.8 and Zhandry's Lemma 5 is not formalized.
- No gap found in the mean proof as written. The draft's text says "the inputs `(0, F^j(c))` for `j ≤ m-2` are distinct except with probability `Σ_{j<m-1} j/ρ`" and the formal count gives the same sum.

# Fourth pass: McDiarmid by boxes, Combes's extension, and Lemma C's concentration half

Branch `q2-model2-classical` of `aryaethn/VCV-io`, head `75a92da7`, on draft PR #1547 (still a draft).

## Result

- **Part 1 (McDiarmid, generic): done, no `sorry`.** `McDiarmidHoeffding.lean` and `McDiarmid.lean`, Mathlib-only.
- **Part 2 (Combes's extension, generic): done, no `sorry`.** `CombesExtension.lean`, built on Part 1.
- **Part 3 (Lemma C, concentration half, instantiated to `Cap`): not attempted.** Blocked by the time budget ("at most a working day in total" for Parts 1 and 2); see below for what it needs.
- **Axioms.** All three files' theorems (41 total) use only `propext`, `Classical.choice`, `Quot.sound`; no `sorryAx`.
- **Builds.** `lake build VCVio` passes (10,207 jobs); the repo's docstring, comment-fence, doc-name, expose-boundary and import checks pass.

## Part 1: McDiarmid's inequality, by boxes

Statement (`McDiarmid.mcdiarmid`). `ι` a `Fintype` with `DecidableEq`, `α : ι → Type` each a
`Fintype`, `DecidableEq`, `Nonempty`; `F : (Π i, α i) → ℝ` with `∀ i x y`, differing only at `i` ⟹
`|F x - F y| ≤ c i`. For `ε ≥ 0`,
`#{x | F x - avg F ≥ ε} / #(Π i, α i) ≤ exp (-2 ε² / Σ (c i)²)`.

- **`McDiarmidHoeffding.lean` (Hoeffding's lemma on a finite type, elementary calculus, no measure
  theory).** `exp_le_secant`: the two-point convexity bound from `convexOn_exp`. `phi_le`: the
  core fact `log ((1-p) + p eʰ) - ph ≤ h²/8`, via `deriv2_bound_le`, a generic lemma (`f 0 = 0`,
  `f' 0 = 0`, `f'' ≤ M` everywhere ⟹ `f h ≤ M h²/2`): `f'` is globally antitone
  (`antitone_of_hasDerivAt_nonpos`, since `f'' ≤ M` holds everywhere, not just on one side), which
  places it on the right side of the line `M·id` on each side of `0`; a second, local, monotonicity
  argument on each side (`antitoneOn_of_hasDerivWithinAt_nonpos`,
  `monotoneOn_of_hasDerivWithinAt_nonneg`) then bounds `f - (M/2)·id²` itself. `finite_hoeffding`:
  assembles these, with `a`, `b` the actual min and max of `g` (not an arbitrary enclosing
  interval), to get the exact constant `c²/8`, not `c²/2`.
- **`McDiarmid.lean` (the induction over coordinates, by boxes).** `sum_box_eq_sum_update` splits
  a box by one coordinate's value (`Fintype.piFinset_update_eq_filter_piFinset_mem` plus
  `Finset.sum_fiberwise`). `box_exp_moment`: for a box full on `S` and a point off it, with
  `Σ F = M |box|`, `Σ exp (lam (F - M)) ≤ |box| exp (lam² (Σ_S c²)/8)`, by `Finset.induction_on S`.
  Adding coordinate `i`: the sub-box means `Mv : α i → ℝ` (one per value of `i`) have mean `M`
  (from the outer hypothesis) and are themselves bounded-difference by `c i`
  (`reindex_update`, pairing the sub-boxes for `v` and `v'` via `Function.update`), so
  `finite_hoeffding` bounds their contribution; multiplying the two bounds and folding in
  `c i²` gives the step. `mcdiarmid`: the case `S = univ` of `box_exp_moment`, then Chernoff's
  method at `lam = 4 ε / Σ c²` (the identity `lam² C/8 - lam ε = -2 ε²/C` holds, via Lean's
  division-by-zero convention, even when `C = Σ c² = 0`, so no case split was needed there; a
  case split was still needed inside `deriv2_bound_le`/`box_exp_moment`'s induction, for ordinary
  reasons).

## Part 2: Combes's extension

Statement (`McDiarmid.combes`). `Y` a nonempty `Finset`, `p := 1 - |Y|/|Π i, α i|`, `F` Lipschitz
on `Y` only, with weighted-Hamming constant `c`: `x, y ∈ Y ⟹ |F x - F y| ≤ wdist c x y`. For
`ε ≥ 0`, `#{x | F x - avg_Y F ≥ ε} / #(Π i, α i) ≤ p + exp (-2 (max (ε - p Σc, 0))² / Σc²)`.
`combes_union` is the same bound over a finite nonempty family `F b`, with `p` counted once:
`+ |B| exp (...)` instead of `+ exp (...)`.

- **`wdist`**: `Σ i, if x i = y i then 0 else c i`, stated with `ite`, not `Finset.filter`, so the
  triangle inequality (`wdist_triangle`) is a single pointwise case split (`by_cases` three times,
  `simp_all`) summed, rather than a set-inclusion argument.
- **`fbar`** (the McShane–Whitney extension): `Y.inf' hY (fun y ↦ f y + wdist c x y)`.
  `fbar_eq_on_Y`: `fbar = f` on `Y`, from the Lipschitz hypothesis. `fbar_bdd_diff`: `fbar` has
  `c`-bounded differences *everywhere*, with **no** hypothesis on `f` off `Y`: only the triangle
  inequality for `wdist`, via `Finset.exists_mem_eq_inf'` to name the minimizing point and a
  two-line `calc`. `fbar_avg_le`: `avg fbar ≤ avg_Y f + p Σc`, from the single pointwise bound
  `fbar x ≤ avg_Y f + Σc` (true for *every* `x`, via the point minimizing `f` on `Y`), applied only
  to the `p |Π i, α i|` points of `Yᶜ` (on `Y`, `fbar = f` exactly).
- **`combes`**: splits `{F x - avg_Y F ≥ ε}` into `Yᶜ` (bounded by `p`) and its intersection with
  `Y` (where `F = fbar`), then applies `mcdiarmid` to `fbar`. The one place the draft's
  `(ε - p Σc)⁺` needed care: the implication "`fbar x - avg_Y F ≥ ε` ⟹ `fbar x - avg fbar ≥
  ε - p Σc`" only goes the right way when `ε - p Σc ≥ 0`; the proof case-splits on its sign, using
  the trivial bound `≤ 1` when it is `≤ 0` (`exp` of `0` is `1`, so the target bound is still met).
- **`combes_union`**: the same proof, with a `Finset.card_biUnion_le` step for the union over `B`
  inside `Y`, and the complement `Yᶜ` still counted once.

## Part 3: Lemma C, concentration half — not attempted

What instantiating `combes`/`combes_union` to §7.8's Lemma C needs, for the next pass:

- **The index type.** `ι := Cap`, `α := fun _ ↦ S` (so `Π i, α i` is `Cap → S`, matching
  `h : Cap → S` in `lemmaC_mean`), reusing `DuplexSplitMean.lean`'s `zeroHalf`/`chainVec_succ_eq_cons`
  link to the group vector.
- **`Y`.** `{h | every depth-L in-tree of `capMap split h` has ≤ M points}`. Its density's
  complement is `inTree_tail_target`'s bound `p_tree = 2 L |Cap| exp (-(M-1)/(L(2L+1)))`
  (`RandomFunctionInTree.lean`).
- **The bounded-differences constant.** The draft's bound (§7.8): changing `h` at one point `c*`
  changes `β_h(B)` by at most `M/|Cap|`, *given* `h ∈ Y` (one of the two functions compared) —
  i.e. the Lipschitz hypothesis is only needed on `Y`, matching `combes`'s hypothesis shape
  exactly. Proving it needs: the points `c` whose squeeze vector depends on `h(0, c*)` are those
  in `c*`'s first-hitting in-tree (within `m - 1 ≤ L` steps), bounded by `M` when `h ∈ Y`.
- **The union.** `B` ranges over the finitely many `(move, round)` choices of `mathcal B`'s
  moves (`≤ 2^ℓ` sets, per the draft); `combes_union`'s `F b` is `β_h(B_b)` as a function of `h`.
- **The final bound.** Combining `combes_union`'s conclusion with `lemmaC_mean` (the draft's mean
  term `β_B + m²/(2ρ)`, already proved) should give exactly the draft's displayed bound
  `β_B + m²/(2ρ) + M√((ℓ+λ)ln 2/(2ρ)) + 2 p_tree M`, after choosing `ε` to make
  `-2ε²/Σc² = -(ℓ+λ)ln 2` (i.e. the Chernoff exponent matches), and bounding `p_tree · |B|`
  suitably — this last match (getting the stated bound's exact constants, as opposed to a bound of
  the same shape) is itself not checked and may need a different choice of `ε` or `M` than the
  obvious one.


# Fifth pass: Lemma C's concentration half, instantiated

Branch `q2-model2-classical` of `aryaethn/VCV-io`, head `60ceac56`, on draft PR #1547 (still a draft).

## Result

- **1a (orbit agreement): done, no `sorry`.** `orbVec_congr`.
- **1b (bounded differences on `Y`): done, no `sorry`.** `betaH_bdd_diff`, plus the
  `@[expose]` fix to `wdist` (`CombesExtension.lean`) and a simplification of `combes`/
  `combes_union`'s hypothesis (global Lipschitz weakened to `c ≥ 0`, since the global form was
  only ever used for that) it needed.
- **The density bridge: done, no `sorry`.** `concY_complement_density_le` (the complement of `Y`
  has density ≤ `inTree_tail_target`'s `p_tree` bound), plus three standalone supporting lemmas
  `density_avg_le`, `density_le_one`, `betaH_avgY_le`.
- **1c (`lemmaC_concentration`): not fully proved — one `sorry`, for a performance reason, not a
  mathematical gap.** The statement is exactly as specified. Every lemma it calls is proved; the
  one step left as `sorry` is the application of `McDiarmid.combes_union` to the family of
  `β_h(B)` indicator functions, which makes Lean's elaborator time out. See below.
- **Axioms.** All 10 fully proved declarations in `DuplexSplitConcentration.lean` use only
  `propext`, `Classical.choice`, `Quot.sound`. `lemmaC_concentration` additionally carries
  `sorryAx`. 11 theorems total in the new file.
- **Builds.** `lake build VCVio` passes (10,209 jobs); the repo's docstring, comment-fence,
  doc-name, expose-boundary and import checks pass.

## 1a: orbit agreement

`orbVec_congr`: if `h` and `h'` agree on `h`'s first `m - 1` orbit points of `c`
(`(Prod.snd ∘ h)^[j] c` for `j ≤ m - 2`), then `OrbitMean.orbVec Prod.snd h c m =
OrbitMean.orbVec Prod.snd h' c m`. Proved by induction on `m`: the base case is
`Subsingleton.elim` (an orbit vector of length 0); the successor case unfolds via
`OrbitMean.orbVec_succ`, reads off `h c = h' c` from the agreement hypothesis at `j = 0`, and
applies the induction hypothesis to the shifted orbit (`Function.iterate_succ_apply`).

## 1b: bounded differences on `Y`

`concY L M` is `{h : Cap → Rate × Cap | ∀ c, (inTreeOf (Prod.snd ∘ h) L c).card ≤ M}`, matching
`inTree_tail_target`'s hypothesis shape. `betaH_bdd_diff`: for `L ≥ m - 1`, `h ∈ concY L M`, and
any `h'`, `|betaH B h - betaH B h'| ≤ wdist (fun _ ↦ M / |Cap|) h h'`.

Proof: let `Delta := {c' | h c' ≠ h' c'}` and `BadC := {c | orbit vector of h at c ≠ orbit vector
of h' at c}`. By the contrapositive of `orbVec_congr`, `BadC ⊆ Delta.biUnion (inTreeOf (Prod.snd
∘ h) (m - 2))` — any `c` whose orbit vector changes must have disagreed at some point of its own
orbit, which is then a point of some `c' ∈ Delta`'s in-tree. Each term of that union has `≤ M`
points (`h ∈ concY L M`, `L ≥ m - 2`), so `card BadC ≤ card Delta · M`
(`Finset.card_biUnion_le`). Each `c ∈ BadC` moves the indicator sum defining `betaH B` by at
most `|Rate|` (one `y : Rate × Cap` per `Rate` value shares the same second coordinate `c`), and
dividing by `|Cap × Rate|` turns this into the stated `M / |Cap|` bound — matching `wdist`'s
definition exactly once `@[expose]`d from `CombesExtension.lean`.

This needed two fixes, both benefiting the whole file: `wdist` in `CombesExtension.lean` was
missing `@[expose]`, so `unfold wdist` failed from this different module (same defeq-visibility
issue as `step`/`St.next` in earlier passes); and `combes`/`combes_union`'s hypothesis was a
needlessly global Lipschitz bound (`∀ i x y, differ only at i ⟹ |F x - F y| ≤ c i`) that was in
fact used only to derive `c ≥ 0` from the trivial case `x = y` — weakened to `hcnn : ∀ i, 0 ≤ c
i` directly, since Combes's whole point is to avoid needing a Lipschitz bound off `Y`.

## The density bridge

`concY_complement_density_le`: `1 - |concY L M| / |Cap → Rate × Cap| ≤ pTreeBound L M`, where
`pTreeBound L M := 2 L |Cap| exp(-(M - 1)/(L(2L+1)))` is `inTree_tail_target`'s bound. Proved via
`Equiv.arrowProdEquivProdArrow`, splitting `Cap → Rate × Cap` as `(Cap → Rate) × (Cap → Cap)`:
`concY`'s complement corresponds, under this equivalence, to the product of all of `Cap → Rate`
with `inTree_tail_target`'s own bad set on `Cap → Cap`, so the two densities agree exactly
(`Finset.card_image_of_injective`, `Finset.card_product`).

Three lemmas extracted standalone from the (originally inline) assembly, so each elaborates fast
on its own:

- `density_avg_le`: `lemmaC_mean` rephrased as `avg_h β_h(B) ≤ |B|/|S|^m + m(m-1)/(2|Cap|)`
  (`S := Rate × Cap`), via `Fintype.card_fun`.
- `density_le_one`: the same average is `≤ 1`, trivially (`Finset.card_le_univ`).
- `betaH_avgY_le`: the `avg_Y β ≤ (1 + 2p)·avg β` step (`p := 1 - |Y|/|Cap → Rate × Cap| ≤ 1/2`),
  given `M ≥ 2 + m²/|Cap|`, assembled via an explicit algebraic identity
  (`field_simp`/`ring`-checked) splitting the needed inequality into two manifestly nonnegative
  terms, rather than chained `nlinarith` calls — those kept failing because `(m)²/(2ρ)` and
  `(m)²/ρ` are different atoms to `nlinarith` without an explicit bridging identity.

## 1c: `lemmaC_concentration` — the performance blocker

The statement matches the task's recipe exactly: hypotheses `L ≥ m - 2`, `M ≥ 2 + m²/ρ`,
`p_tree ≤ 1/2`, a family `B` of `≤ 2^ℓ` sets each with `β_B ≤ 1`; conclusion, the fraction of `h`
with some `β_h(B) > β_B + m²/(2ρ) + M√((ℓ+λ)ln 2/(2ρ)) + 2 p_tree M` is `≤ p_tree + 2^{-λ}`.

The setup (`ρ`, `p_tree`, `Y`, `p`, the constant weight vector `cwt`, and the bridge from
`betaH_bdd_diff`'s `concY`-based conclusion to the `Y`/`cwt`-based form `combes_union` needs) and
the final Chernoff algebra (combining `combes_union`'s conclusion with `betaH_avgY_le` and
`concY_complement_density_le` via the subset argument of the fourth pass's Part 3 writeup) were
both separately confirmed, by binary-search truncation to standalone test files, to elaborate in
under 30 seconds each. The one step that would not elaborate, under any tested budget, is the
single application

```
McDiarmid.combes_union (c := cwt) hYne hcnn hLip ε
```

to the family `fun (b : B) ↦ betaH (b : Finset _)`. This was isolated by binary search
(replacing successive tail portions of the monolithic proof with `sorry` and timing what
remained): the full proof times out at 1,000,000 and at 4,000,000 `maxHeartbeats` (~2.5 minutes
wall-clock each); removing everything from this one `have := combes_union ...` application
onward (replacing it with `sorry` immediately) drops the time to ~22 seconds; keeping just this
one line, with `sorry` immediately after it, still times out. Supplying the `Nonempty ↥B`
instance by hand (`Finset.Nonempty.to_subtype`) did not help. The content of this step —
`combes_union` at `ε := p·M + M√((ℓ+λ)ln 2/(2ρ))`, matched against `(ε - p·Σc)⁺ = M√(...)` and
`-2(M√(...))²/Σc² = -(ℓ+λ)ln 2` — is unchanged from the fourth pass's Part 3 recipe; this is a
Lean elaboration performance issue with this specific term, not an unresolved step of the
argument. `lemmaC_concentration`'s proof is left as this one documented `sorry`, per the task's
own stated fallback ("if 1b is the blocker, prove 1c with 1b as an explicit hypothesis first,
then report") — here 1b was not the blocker, so 1c is reported with everything else in place and
only the `combes_union` application itself open.

## What the draft needs

- The draft can cite 1a (`orbVec_congr`), 1b (`betaH_bdd_diff`), and the density bridge
  (`concY_complement_density_le`) as fully formalized, matching §7.8's informal argument exactly.
- `lemmaC_concentration`'s statement is formalized exactly as the draft states it; its proof is
  not complete in Lean, pending a fix to this specific elaboration timeout (likely either a
  further-split term, a `combes_union` variant stated to avoid building the `Finset` coercion to
  a type inline, or a Lean/Mathlib-side fix). The mathematical argument itself needs no change.


# Sixth pass: removing the one sorry in lemmaC_concentration

Branch `q2-model2-classical` of `aryaethn/VCV-io`, head `0879a5c7` (draft PR #1547, still a
draft — this is the last `sorry` on the branch; the classical half of Theorem Q2-II is now
complete in Lean).

## Result

- **`lemmaC_concentration`: done, no `sorry`.** The one remaining gap from the fifth pass is
  closed.
- **Axioms.** `#print axioms lemmaC_concentration` gives `[propext, Classical.choice,
  Quot.sound]` only. Every declaration in `DuplexSplitConcentration.lean` (11 theorems/lemmas,
  plus `betaH`, `concY`, `pTreeBound`) and the one new lemma added to `CombesExtension.lean`
  (`combes_union_fun`, 13 theorems/lemmas total in that file now) use the same three standard
  axioms; no `sorryAx` anywhere on the branch.
- **Builds.** `lake build VCVio` passes (10,209 jobs; the only remaining `sorry`s in the whole
  library are six lines in four pre-existing files from #1509 — `Commutator.lean` (1),
  `DuplexStateRestoration.lean` (2), `PermMultiExtractable.lean` (2), and
  `SharedMultiExtractable.lean` (1) — unrelated to this work); the repo's docstring,
  comment-fence, doc-name, expose-boundary and import checks pass.

## 1a: the diagnosis

At `set_option maxHeartbeats 400000 in set_option trace.profiler true in`, run on the failing
`have hcombes := McDiarmid.combes_union (c := cwt) hcwtnn hYne hLip (ε := ...) (...)` line alone
(reproduced in a standalone test file with the same setup as `lemmaC_concentration`, down to
`hbetaH_bdd` and `hLip`): the application did **not** time out once one specific thing was
fixed. The original code built the family as `set F : ↥BFam → (Cap → Rate × Cap) → ℝ := fun b ↦
betaH (b : Finset _)`. Supplying `(b : Finset _)` instead of pinning the exponent explicitly left
a metavariable (`?m.550 b`, in the elaborator's own error text) for `n` unresolved at the point
`F` was defined; `combes_union`'s own application then had to carry and eventually resolve this
metavariable through a much larger surrounding context (the Chernoff algebra, the `rw`s on
`hcwtsum`/`hcwtsq`), which is almost certainly what the earlier binary search located as "the
`combes_union` application itself" — the symptom (the time sink) and the cause (an unresolved
exponent metavariable introduced one line earlier, at `F`'s own definition, not inside
`combes_union`) were two different `have`s. Writing the coercion as `(b.1 : Finset (Fin (n + 1) →
Rate × Cap))` instead, pinning `n` immediately, made the profiler trace show `combes_union`'s own
`[Elab.step]` entry taking well under a second; the isolated test file (down through `have
hcombes := ...; trivial`) compiled end to end in under 2 seconds at `maxHeartbeats 400000`,
against the original's `>4,000,000`-heartbeat, ~2.5-minute timeout. (The diagnosis did not single
out instance synthesis or `unfold betaH` as the cost: with the exponent pinned, no step shows a
large `[Meta.synthInstance]` or `whnf` entry at all.)

## 1b: the fix — `combes_union_fun`

Even with the diagnosis above, the task's primary fix (never let `betaH` meet the `↥BFam`
subtype coercion `combes_union` itself uses) was followed, since it is the more robust route and
was requested regardless of what 1a found. `CombesExtension.lean` gains

```
theorem combes_union_fun {κ : Type} (B : Finset κ) (hB : B.Nonempty) {c : ι → ℝ}
    (hcnn : ∀ i, 0 ≤ c i) {Y : Finset (Π i, α i)} (hY : Y.Nonempty) (F : κ → (Π i, α i) → ℝ)
    (hLip : ∀ b ∈ B, ∀ x ∈ Y, ∀ y ∈ Y, |F b x - F b y| ≤ wdist (fun i ↦ c i) x y) {ε : ℝ}
    (hε : 0 ≤ ε) : <combes_union's conclusion, the union over `b ∈ B` instead of `b : ↥B`>
```

indexed by a plain `Finset κ` and a non-dependent `F : κ → ... → ℝ`, instead of
`combes_union`'s `{B : Type} [Fintype B] [Nonempty B] {F : B → ... → ℝ}`. Proved by instantiating
`combes_union` once, abstractly, at the subtype `↥B` with `F' := fun b : ↥B ↦ F b.1` — so the
expensive instantiation (subtype coercion, `Nonempty ↥B` via `Finset.Nonempty.to_subtype`,
`Fintype.card_coe : Fintype.card ↥B = B.card`) happens exactly once, generically, with no
complicated `F` in view — then translating the conclusion's bounded existential
(`Subtype.exists`, `exists_prop`) from `∃ b : ↥B, P b.1` back to `∃ b ∈ B, P b`.

`lemmaC_concentration`'s proof now calls `McDiarmid.combes_union_fun BFam hBne hcwtnn hYne betaH
hLip hεnn` directly — `betaH` is passed as the plain function it already is, never coerced
through a subtype — then follows exactly the Chernoff recipe of the module's docstring: `rw [←
hpdef, hcwtsum, hcwtsq] at hcombes` folds the conclusion's sums into `p`, `M`, `M²/ρ`; `ε - p·M =
M√((ℓ+λ) log 2/(2ρ))` is nonnegative, so the `max (·) 0` drops; the exponent simplifies to
`-(ℓ+λ) log 2` (`field_simp` after `Real.sq_sqrt`), and `Real.exp` of that is `2^(-ℓ)·2^(-λ)`
(`Real.rpow_add`/`Real.rpow_def_of_pos`); `|BFam| ≤ 2^ℓ` (`hBcard`, via `Real.rpow_natCast`)
caps the whole exponential term at `2^(-λ)`. A subset argument (`hsub`, closed by `nlinarith` from
`havgY_le` and `hple : p ≤ p_tree`) shows the target bad event is contained in `combes_union_fun`'s
own bad event, so `Finset.card_le_card` (found automatically by `gcongr`'s discharger from `hsub`
in context) finishes the count comparison. The whole proof, end to end, builds in about 20
seconds — no elaboration-performance issue remains.

## 1d: the hypothesis-consistency check

Rereading the actual Lean statements (not the fifth pass's prose): `betaH_bdd_diff {n L M : ℕ}
(hL : n - 1 ≤ L) ...` and `lemmaC_concentration {n L M ell lam : ℕ} (hL : n - 1 ≤ L) ...` already
use the **same** hypothesis, `n - 1 ≤ L`, with the same `n` (both have `B : Finset (Fin (n + 1) →
...)`, so the orbit-vector length is `n + 1`). There was no mismatch in the code. The fifth-pass
report's prose describing `betaH_bdd_diff` as needing "`L ≥ m - 1`" was a wording slip: with the
draft's `m` being the orbit-vector length and the Lean code's `n = m - 1` throughout this file,
`n - 1 ≤ L` is `L ≥ m - 2`, matching `lemmaC_concentration` exactly — it should have read "`L ≥ m
- 2`" there too. `lemmaC_mean (n(n-1)/(2ρ))` and `density_avg_le (n(n-1)/(2ρ))` use this same `n`
convention and agree with each other exactly (both give `(m-1)(m-2)/(2ρ)` in the draft's `m`); no
Lean statement needed to change.

## What the draft needs

The classical half of Theorem Q2-II — Lemmas A, B, C (mean and concentration), D, and the bridge
to the replay — is now formalized in Lean with no `sorry`, standard axioms only. The draft can
cite every lemma and theorem name in this report and the fifth pass's as matching a completed,
checked Lean proof.


# 7th pass: draft PR #1547 rebased onto #1509's new head

Branch `q2-model2-classical` of `aryaethn/VCV-io`, head **`de9c4db3`** (was `0879a5c7`), on **`d7d01c33f5d9`**, #1509's new head (was `cc9eba74`). Force-pushed with `--force-with-lease` pinned to the old head `0879a5c7`; this updates draft PR #1547. No comment was made on the PR.

## Result

- **The rebase was clean and changed nothing of ours.** #1509's new commit `d7d01c33` ("remove refuted unrestricted Merkle multi-extractability targets") touches only `VCVio/Quantum/VC/Merkle/PermMultiExtractable.lean` and `SharedMultiExtractable.lean` (12 insertions, 96 deletions). The nine commits of #1547 replayed with no conflict, and `git diff 0879a5c7 de9c4db3` over `VCVio/Quantum/Oracle/` and `VCVio.lean` is empty: the ten files under `VCVio/Quantum/Oracle/Permutation/` are byte-identical to the sixth pass's.
- **Builds.** `lake build VCVio`: exit 0, **10,209 jobs**, no error (run alone, under a swap watchdog, peak 3.8 GB).
- **No `sorry`, `admit` or `axiom` in the ten files** (`CombesExtension`, `DuplexSplit`, `DuplexSplitConcentration`, `DuplexSplitDatabase`, `DuplexSplitFlip`, `DuplexSplitMean`, `McDiarmid`, `McDiarmidHoeffding`, `RandomFunctionInTree`, `RandomFunctionOrbit`); text search, code lines only.
- **Axioms** (`Lean.collectAxioms`, `lake env lean`), each `[propext, Classical.choice, Quot.sound]` only: `Quantum.lemmaC_mean`, `Quantum.lemmaC_concentration`, `Quantum.inTree_tail_target`, `Quantum.DuplexGrindingProtocol.flip_imp_escapeAt`, and the bridge to `IsRBREscapeBounded`: `Quantum.DuplexGrindingProtocol.escapeAt_iff_mem_escapeSet` (`DuplexSplitFlip.lean:369`, "`EscapeAt` is the event `IsRBREscapeBounded` bounds"), `IsRBREscapeBounded.density_escapeSet` (`:358`), `escapeAt_iff_replay` (`:386`), `mem_escapeSet`; also `flip_imp`.
- **`sorry`s left in the library: 4 code lines in 3 files, all #1509's** (the sixth pass counted 6 in 4 files): `DuplexStateRestoration.lean:494`, `:516`, `Commutator.lean:100`, `PermMultiExtractable.lean:1353`. `d7d01c33` removed the two targets `SharedMerkle.shared_isMultiExtractableWith` (the draft's Lemma O4 target; "refuted in MuncleUscles/pq-theory#2155") and `PermMerkle.perm_merkle_multiExtractable_target` ("same unrestricted `ivExtract` issue", #2157), which took `SharedMultiExtractable.lean`'s one `sorry` and one of `PermMultiExtractable.lean`'s two.

## Report only: does `lemmaC_concentration` need `[Zero Rate] [Nonempty Rate] [Nonempty Cap]`?

`pq-theory#2138` enrolled the statement without these three instances. I did not change the PR. In a scratch file outside the repository (`import VCVio.Quantum.Oracle.Permutation.DuplexSplitConcentration`, the same `variable` line, then `omit [Zero Rate] [Nonempty Rate] [Nonempty Cap] in` before a copy of the theorem):

- **The statement builds without them.** With the proof replaced by `sorry`, `lake env lean` gives exit 0 and the single warning "declaration uses `sorry`". `betaH`, `concY` and `pTreeBound` do not need the instances to be stated.
- **The current proof does not build without them: 8 errors, all `failed to synthesize`, none before the proof's first line.** By class:
  - `[Zero Rate]`, 4 sites: `concY_complement_density_le` (proof line 28), `betaH_bdd_diff` (60), `betaH_avgY_le` (65), `density_le_one` (68). These four helper lemmas carry `[Zero Rate]` in their own signatures, because it is in their files' `variable` line, **not because their statements mention `0`**. I did not test whether their proofs use it.
  - `[Nonempty Cap]`, 2 sites: `Fintype.card_pos` for `Cap` (23) and `pTreeBound_nonneg` (25).
  - `[Nonempty Rate]` (with `[Nonempty Cap]`), 2 sites, through `Nonempty (Rate × Cap)`: `Fintype.card_pos` for `Cap → Rate × Cap` (30), and `McDiarmid.combes_union_fun`'s `∀ i, Nonempty (α i)` (84).
- **So yes, the proof uses all three**, at the eight sites above. **The statement is still true without them [I, not proved in Lean]**: if `Cap` is empty, `Fintype.card (Rate × Cap) = 0` and every division in the threshold is `x / 0 = 0`, `betaH B h = 0` for the one function, so `0 > threshold ≥ 0` is false and the filter is empty; if `Rate` is empty and `Cap` is not, the function space is empty, its card is 0 and the left side is `0/0 = 0 ≤` the right side. Either degenerate case gives a left side of 0 against a right side that is nonnegative. Dropping the instances would need those two cases split off, and `[Zero Rate]` removed from the four helpers (or from `lemmaC_concentration`'s context by another route). I did not do either.

## Also noticed (not ours, not changed)

- `VCVio/Quantum/VC/Merkle/PermMultiExtractable.lean:41` (#1509's docstring) says "`4` calls for 512 B level-0 leaves, `2` calls …": after leanVM #1289 a level-0 leaf is `8·lanes` bytes (33 to 64 words for every stack above `2^16`, so 2 to 4 calls), not 512 B (`l19-report.md` item 3).
- The removed `shared_isMultiExtractableWith` was the Lean form of the draft's O4. The draft's O4 does not restate it unrestricted (it localizes the IV and fixes each tree's `(height, width)` before its root, `l19-report.md` item 3b), but nothing on the branch now states it; #1567 is the PR that carries "its localized-IV proof" according to `d7d01c33`'s message [I: I did not read #1567].

## What the draft needs

- Nothing changes in the statements of the classical half of Q2-II: every name in the fourth to sixth passes is as before, at `de9c4db3`.
- Any sentence that cites `SharedMerkle.shared_isMultiExtractableWith` or `perm_merkle_multiExtractable_target` as an open target on #1509 is out of date (the draft v0.11 names neither).
