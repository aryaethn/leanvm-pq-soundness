# PQBridge report 2: L6, L7, L8

Branch `scratch/pq-bridge` (worktree `work/leanVM-pq-bridge`, from `ca09ce81`), commits `7895f7c4b3` (L6, L7) and `fa8ac52eba` (L8). Not pushed. All code is in `formal/lean_vm/LeanVM/Protocol/PQBridge.lean`; nothing imports it. Line numbers below are in that file.

## Summary

- L6: **proved.** `hl₁` is discharged; `D_at_first_commit'` has no decomposition hypothesis.
- L7: **proved** against a Lean definition of the sponge run, `runHist`. The link from `runHist` to the real `Compile.run` is per clause (equations), not a simulation theorem. See "Not proved".
- L8: **(a), (b), (c) proved**, with three deviations from the definition as written in the prompt. Each is forced by a counterexample and is stated in "What L8 changed". One of them (the placement of `E`) matters for draft §6.3 if it is moved to the `Good`-based state.

Checks:
- No `sorry`, `admit`, `native_decide`, `unsafe` or `axiom` in the file (grep).
- `#print axioms` on all 97 theorems: each depends on a subset of `propext`, `Classical.choice`, `Quot.sound`; no `sorryAx`.
- `warningAsError` is on and `lake-build.py` reports `Build completed successfully (8985 jobs)`.
- Build time, `python3 -I lake-build.py lean_vm LeanVM.Protocol.PQBridge --mem 5 --jobs 3`, imports already built: 30 s in-script, 45 s wall. The import cone was built in the previous round (36 min 14 s, plus 3 min for `SkelFull`).
- Not run: the whole project's `lake build` / `check-all.sh`.

## L6: the first commitment's history is a return of `readAnnouncedSizes`

| Statement | Where |
|---|---|
| `ReadsOnly`: a program tree with only `ret`, `fail`, `read` | 749 |
| `ReadsOnly.bind` (758), `ReadsOnly.after` (nodes after a history stay reads-only, 772), `ReadsOnly.commits_nil` (a history of a reads-only program has no commitment, 793) | 760–793 |
| `readsOnly_readAnnouncedSizes` (the node-kind lemma: `readAnnouncedSizes` is reads-only, from `readScalars`, `require`, `liftOption`) | 829 |
| `commitStack_bind_after_cons` (an event after the root's program is the commitment) | 850 |
| **`first_commit_decomp`**: `Reachable (h ++ [commit ht w W])` and `commits h = []` give `∃ a, readAnnouncedSizes.after h = some (.ret a)` | 876 |
| **`D_at_first_commit'`**: `Reachable (h ++ [commit ht w W])`, `commits h = []` give `D (h ++ [commit ht w W])`; no `hl₁`, no acceptance, no candidate hypothesis | 905 |

Proof of `first_commit_decomp`: `leanVmVerifierProgram_eq` and `vePre` put the verifier's tree as `readAnnouncedSizes.bind G`. `after_bind_cases` gives two cases.
- A node of `readAnnouncedSizes` itself. It is reads-only, so it is never a commitment; the only way to reach the commit node is `q = ret a`, which is the conclusion.
- A node after a return, with `l₂ ≠ []`. The first event of `l₂` is the root's commitment (`commitStack_bind_after_cons`), so `h` contains a commitment, contradicting `commits h = []`.

I replaced the earlier "no commitment" predicate by the stronger reads-only one, because L8 also needs "no challenge before the first commitment".

## L7: every group starts at a block with a nonzero tag lane, against the sponge run

| Statement | Where |
|---|---|
| `Supply`: the prover's contributions `Ev` does not record (the `i`-th nonce, the `i`-th commitment's two root halves) | 923 |
| `evOps`: the sponge operations at an event, as `Compile.run` performs them (read: absorb with `dsObserve`; sample: squeeze; grind: `absorbNonce`; commit: two absorbs; query: none) | 930 |
| `runHist`: **a Lean definition** of the sponge run along a history, on a permutation that logs its inputs | 947 |
| `runHist_append` (a run splits at any event) | 954 |
| `runHist_inv`: along any history `h` with `after h = some q` the queue stays valid, and a challenge waits only where the next node is a sample (uses `grindThenSample_leanVmProgram`) | 1007 |
| `TagLane`: some slot's fourth lane is nonzero | 1081 |
| **`group_start_along`**: for every `Reachable` history `h ≠ []` with `Boundary h`, any seed state, any permutation `F`, any `Supply`: `runHist` ends with a valid queue, and (i) if `h` ends in a scalar or commitment: the queue is nonempty, no challenge waits, the next permutation (the group's first squeeze) takes `duplexInput sp` with `TagLane`, and `(squeeze …).run l` logs exactly `l ++ [duplexInput sp]`; (ii) if `h` ends in a proof of work: the last logged block, the nonce's own permutation, has `TagLane` | 1094 |
| `run_read_sponge`, `run_sample_sponge`, `run_grind_sponge`, `run_commit_sponge`: the equation of each `Compile.run` clause, in any monad: at the node, `run` updates the sponge by exactly the operations `evOps` lists | 1166–1188 |

Note on case (ii). After a grind the queue is empty: the nonce's permutation consumed it, and its output is the next challenge (`ground`). So "nonempty valid queue" holds after a scalar or a commitment; after a grind the statement is about the block the nonce was permuted in, whose slot has the nonce's tag `4`.

### Not proved: the simulation theorem

`runHist` is faithful to `Compile.run` clause by clause (the four equations above; the opening clause touches no sponge, so `evOps` is `[]`). What is missing is a single theorem: "if `Compile.run (logPerm F) P s` returns, there is a history `h` and a `Supply` with `P.after h = some (ret a)` and `s'.sponge = (runHist … h s.sponge).1`". Two things stand in the way.
1. The real `run`'s log also contains the Merkle permutations of the `query` clause (`openWith` hashes through the same `π`). `runHist`'s log is the sponge-only subsequence, so the statement has to be about the sponge state (or the log filtered by call site), not the whole log.
2. The induction needs a supply-shifting lemma (`runHist` at index `i + 1` of a supply is `runHist` at `i` of the shifted supply). I did not write it.

Also, `Reachable` histories are the extractor's histories; a real run's history need not be `Reachable` (its openings need not be answered from committed words). `runHist_inv` therefore needs only `after`, and `group_start_along` takes `Reachable` only to get the last event's node.

## L8: a knowledge state function

### Definitions

| Definition | Where |
|---|---|
| `Pv`, the verifier program | 1211 |
| `Wit := Σ s, Column (leanIsaμ prog s)` (`extractStack`'s type) | 1215 |
| `RelW w := M3Holds (leanIsaInstance prog w.1) input w.2`, i.e. `(x, w) ∈ R` | 1218 |
| `Good h := ∃ s ρ W, announced = some (s, ρ) ∧ firstWord h = some W ∧ ∃ q ∈ Candidates … W, M3Holds … q`, i.e. `Good W` with the sizes and the first word read off the history | 1228 |
| `extractHist`, `E h w := (extractHist h).getD w`: the candidate `extractStack` picks (classical choice), else `w` | 1236, 1248 |
| `KState`: before the first commitment `RelW w`; from the first commitment to the first challenge `RelW w ∧ Good h`; on a full history that has had a challenge, accept; otherwise `Good h ∨ ¬ D h` | 1257 |

### What L8 changed relative to the prompt

1. **The "first commitment" window runs to the first challenge.** The prompt gives `RelW w ∧ Good W` at the history ending in the commitment and `Good W ∨ ¬D` after it. In the Lean model the proof of work after the commitment is a separate prover move, and with the two states split at the commitment, (a) is false: take `w ∉ R` and `Good W`; the state is 0 at the commitment and 1 at the next grind. So the first-message state applies to every history that has a commitment and no challenge yet (`doom_C1` shows doom holds on all of these). This matches the draft's round structure, where the nonce belongs to the first prover message.
2. **`E` is applied at both ends of a group, and it is not the identity afterwards.** `(b)` is stated with the pre-state and the post-state both at `w' := E h w`. Evaluating the pre-state at `w` and only the post-state at `E h w` would make (b) false at round 1: for `w ∉ R` with `Good W`, the pre-state is 0 and the post-state is 1 with probability 1 (the extractor supplies a witness in `R`). This matches CDHZ's `KState(…, E(…))` form. It matters for the `Good`-based state of this prompt, not for the draft's `¬D`-based one: with `¬D` at round 1 (which is 0, since `D` holds there) the post-state is `¬D` and the pre-state at `w` is harmless. So draft §6.3 as written (`E_RRBR` only on the post-state) is fine only because its state is `R ∧ ¬D`; if the draft is changed to `R ∧ Good W`, `E` has to be applied to the pre-state too. After the first group `KState` does not depend on its witness argument, so "identity after" and "`Ext(W)` after" give the same state. `relW_E_of_good` (1314): where `Good h` holds, `E h w` satisfies the relation.
3. **"Full" is a verdict only on a history that has had a challenge** (the full test comes after the first-message test). I did not prove that every full history of the verifier contains a challenge; for a hypothetical full history with a commitment and no challenge the state would be `RelW w ∧ Good`, not accept. (a), (b), (c) do not need it.

`Good` has no admissibility conjunct and `RelW` is `M3Holds` only; `Extracted` also asks `s.Admissible`. On reachable histories admissibility comes from `good_of_readSizes`; I did not add it to `RelW`.

### Supporting lemmas

| Statement | Where |
|---|---|
| `announced_of_append` (the announced sizes of a history that has a commitment are those of any extension, both directions via `announced_append`), `good_append`: `Good (h ++ t) ↔ Good h` once `commits h ≠ []` | 1283, 1304 |
| `node_at_C0`: along a history with no commitment the verifier's next node is no sample and no query (no group before the first commitment) | 1332 |
| `no_challenge_C0`: such a history has no challenge event | 1353 |
| `doom_C1`: doom holds on every reachable history with a commitment and no challenge (induction on `Reachable`; at the first commitment it is `D_at_first_commit'`, afterwards `CertG.read/grind/commit`) | 1380 |
| `esc_leaf`, `esc_mono`, `esc_chal_mono`: if the leaves of a group (prover-move nodes and an accepting return, along the group) leave `D'` whenever they leave `D`, then `esc D' ≤ esc D` | 1445, 1463, 1512 |

### The three clauses

| Clause | Statement | Where |
|---|---|---|
| (a) | **`kstate_prover_move`**: for every `w`, a prover move the program expects and that keeps the run reachable maps `¬KState h w` to `¬KState (h ++ [e]) w`. Uses `prover_move_keeps_doom`, `good_append`, `no_challenge_C0`, and for a move into an accepting full history `accept_not_doomed_of_not_good` | 1539 |
| (b) | **`kstate_group`**: for a reachable boundary `h` at a challenge or opening node, `¬KState h (E h w)` gives `esc (fun h' ↦ ¬KState h' (E h w)) h p ≤ (stmtCert O prog input).ε h`. `esc` of that predicate is the probability, over the group's uniform challenges, of reaching the next prover move or the verdict with `KState = 1`. Proof: `¬Good ∧ D` at `h` (`doom_C1`, `D_at_first_commit'` via it, or the C2 case), then `esc_chal_mono` against `D` and `group_escape` (L2) | 1608 |
| (c) | **`accept_not_doomed_of_not_good`**: an accepting reachable history with no good candidate is not doomed (`final`, then `goodRun_cand`; `Good` is exactly what `goodRun_cand` returns). **`accept_not_doomed_of_not_good'`**: the same from the decomposition at the first commitment, by calling `no_candidate_not_doomed_accept` itself. **`kstate_accept_escape`**: the statement of (c) as asked (alias) | 1405, 1414, 1655 |

How (c) enters (b): at a leaf `ret true` the state is "accept", which is 1, so the bad event 0→1 is "accept while `¬Good`". `accept_not_doomed_of_not_good` makes that history leave `D`, which is the event `esc D` counts. At a prover-move leaf the state is `Good ∨ ¬D`, which is `¬D` when `¬Good`.

A prover move that ends in the accepting return (a final scalar before `ret true`) is covered by (a), not by a group: `¬KState` before gives `¬Good ∧ D`, doom is kept, and accept is impossible by (c).

## Not proved (summary)

1. The simulation theorem from `Compile.run` to `runHist` (L7). Missing: sponge-only log vs the Merkle calls in the real log, and a supply-shifting lemma.
2. That every full history of the verifier contains a challenge (affects only the definition of `KState` on a degenerate history).
3. `KState` at `⊥` is `RelW w` and nothing is claimed about it: `D` starts `False` (`leanVmSpec … (fun _ ↦ False)`), so CDHZ's condition on the initial state is not an instance of this certificate (as in report 1).
4. Admissibility is not part of `RelW`/`Good`.
5. Not run: the full `lake build` / `check-all.sh` of `lean_vm`.

## Reproduce

```
cd work/leanVM-pq-bridge/formal
python3 -I lake-build.py lean_vm LeanVM.Protocol.PQBridge --mem 5 --jobs 3
cd lean_vm && lake env lean <file with `#print axioms` for each theorem>
```
