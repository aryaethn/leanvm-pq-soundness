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
