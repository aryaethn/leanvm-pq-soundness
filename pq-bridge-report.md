# pq-bridge report: leanVM's doom certificate against CDHZ's round-by-round definitions

*2026-12-08. Branch `scratch/pq-bridge` from `ca09ce81`, commit `b5859d3a7a`, not pushed. It lives in the worktree `work/leanVM-pq-bridge/`, because the main clone `work/leanVM` has uncommitted edits to two spec files on another branch (`docs/spec-grinds-and-merged-messages`) that are not mine, and I left them alone.*

**New code:** `formal/lean_vm/LeanVM/Protocol/PQBridge.lean`, 739 lines. Nothing imports it (grep over `formal/`).

**Status:**
- No `sorry`, `axiom`, `native_decide`, `admit`, `unsafe` or `implemented_by`.
- `#print axioms` on all 52 theorems: only `propext`, `Classical.choice`, `Quot.sound`. No `sorryAx`.
- Lean v4.36.0, `warningAsError` on. The file builds with no warnings.

All `file:line` references below are to `formal/lean_vm/LeanVM/Protocol/PQBridge.lean` unless a path is given.

---

## L3. The pointwise form of `doomed_of_not_extracted`

**Verdict on your stop condition: acceptance is used for the shape of the run only.** In `doomedRun_of_verify` (`EndToEnd/Sound/Theorem.lean:640`), acceptance is used for exactly two things:
1. To decompose the run through the ghost program (`leanVmProgramG_ret`, `after_bind_ret`).
2. To get `WellShaped` for every committed word, from `after_extractedHistory`.

Reachability gives both: the first from the program's structure, the second from `Reachable.commit`'s own `WellShaped` hypothesis. So the stop condition did not trigger.

**A finding that changes the question.** The doom at the first commitment does not depend on candidates at all. `doomed_of_not_extracted` gets its doom from `doomedRun_of_verify hv` and uses `hne` only for the second conjunct, `¬ stmtG`. `RootDoom` (`Sound/Assemble.lean:331`) is just "level 0's shape, and a first word exists". Candidates enter in two later places: `leftBad` after the OOD sample, and `final`, via `GoodRun`.

So I proved the unconditional form, and the form you asked for follows from it.

| Statement | Line |
|---|---|
| `D_at_first_commit`: if `(readAnnouncedSizes bc).after l₁ = some (.ret a)` and `leanVmVerifierProgram bc pd` is `Reachable` at `l₁ ++ [Ev.commit ht w W]`, then `(stmtCert O prog input).D (l₁ ++ [Ev.commit ht w W])`. | 235 |
| `D_at_first_commit_of_no_candidate`: your form. With `announced sizes = s` and `∀ q ∈ Candidates (leanIsaμ prog s) a.2 (O.thr₀ …) W, ¬ M3Holds …`, the same conclusion. The candidate hypothesis is unused (the argument names are `_ha`, `_hno`). | 280 |
| `no_candidate_not_doomed_accept`: where the candidates actually bite. Under the same no-candidate hypothesis, no accepting reachable history extending `l₁ ++ [commit W]` is doomed. Proof: `CertG.final`, then `goodRun_cand`, then `announced_eq` and `firstWord_append` to identify `(s, ρ, W)`. | 295 |
| `reachable_commit_inv'`: inversion of `Reachable (h ++ [commit])`. | 112 |
| `commitStack_bind_commit`: `(commitStack …).bind f = commit …` forces the first ladder level's shape. | 41 |

**For the CDHZ mapping:** a KState that says "doomed iff the extractor fails" cannot be read off `D` at round 1, because `D` holds there regardless. The extractor's failure is carried by `final` (L2(c)) and by the OOD group's escape. If the draft's F4 wants `¬D` when Ext succeeds, that is not a property of this certificate.

**Not proved:** that every reachable history ending in the first commitment decomposes as `l₁ ++ [commit]` with `l₁` a return of `readAnnouncedSizes`. It is a hypothesis (`hl₁`) of all three theorems. I checked that deriving it needs a lemma on the node kinds `readAnnouncedSizes` can pass through, plus a rule-out of a second commitment inside `after_bind_cases`. It is not hard, but I did not do it.

## L2. `CertG` as round-by-round clauses

| Clause | Statement | Line |
|---|---|---|
| (a) | `prover_move_keeps_doom`: for `e` a read, grind or commit with `Reachable (h ++ [e])` and `D h`, then `D (h ++ [e])`. Via the inversions `reachable_read_inv` (66), `reachable_grind_inv` (88) and `reachable_commit_inv'` (112), then `C.read`, `C.grind` and `C.commit`. | 143 |
| (b) | `group_escape`: `Reachable h`, `Boundary h`, `P.after h = some p` with `p` a sample or query node, and `D h` give `esc C.D h p ≤ C.ε h`. | 161 |
| (c) | `accept_not_doomed`: for `C : Cert P`, `Reachable h` and `P.after h = some (.ret true)`, `¬ C.D h`. | 168 |

**(b) is the field `CertG.group` restated.** The repo's own probability notation for a group is `esc`, so I did not invent another one. To make clear that `esc` is the uniform-challenge escape probability:
- `esc_sample` (198): `esc D h (sample k) = |E|⁻¹ · Σ_c esc D (h ++ [sample c]) (k c)`.
- `esc_query` (202).

**Merged groups are single `Boundary` groups.** This is proved in general, not for the verifier's two specific pairs:
- `not_boundary_sample` (177) and `not_boundary_query` (181): no history ending in a challenge or an opening is a `Boundary`, so `CertG.group` can only fire before the first challenge of a run.
- `esc_sample_sample` (214): the escape of two consecutive samples is one double average, a single term charged once.
- `boundary_of_prover_move` (186) and `boundary_cases` (191): a boundary history is `[]` or ends in a prover move.

Applied to the verifier: the public-input challenge $r_m$ plus Keccak's first claim form one group, as do a GKR layer's $y$ plus the next combiner.

**Not proved:** that those two adjacencies hold in the verifier program itself (no prover message between the two samples). The evidence is:
- Lean's own statement, `Sound/Theorem.lean:120-124`, with `frontErrors`.
- `Front/BusGkr.lean:23-37`.
- My counters from the previous task: 12 merged messages per proof, of which 11 bus GKR and 1 Keccak.

Also, (i) of CDHZ Def. 3.3 ("on a false statement, the invariant holds before any message") is **not** an instance of this certificate: `D` starts as `False` (`leanVmSpec … (fun _ ↦ False)`). Doom is created at the first commitment (L3).

## L4. The sponge model

The Lean sponge is `Statement/Verifier/Transcript.lean:48-100`, generic in a monad and a permutation. I ran it in `StateM (List KeccakState)` with a permutation `logPerm F` that logs each block it is given (`logPerm`, 411). The `Ev` history does not record nonces or root halves (`Compile/Prog.lean:23-31`, `Ev.grind b`, `Ev.commit h w word`), so the sponge-level statements are over `PMove`s and `SOp`s, with the scalars as free parameters.

### (a) The block history determines the scalar and nonce stream

| Statement | Line |
|---|---|
| `decodeBlock`: reads a block's rate lanes four at a time, until a tag lane is zero. | 338 |
| `decodeBlock_duplexInput`: for a valid queue (at most 4 entries, tags nonzero and below $2^{64}$), `decodeBlock (duplexInput sp) = sp.pending`. | 402 |
| `absorb_spec`, `squeeze_spec`, `nonce_spec`: each operation's step. | 484, 500, 521 |
| `stream_from_blocks`: for any list of operations from a valid sponge, the logged blocks decoded, followed by the final waiting queue, equal the initial queue followed by the absorbed (scalar, tag) stream. | 553 |
| `stream_unique`: two runs with the same log and the same final queue absorbed the same stream (nonces included, tag 4). | 578 |

The sponge's own `absorb` does not reject a waiting ground challenge (the verifier's `run` does), so these hold with or without one.

### (b) Every `Boundary` group starts at a nonzero tag lane

| Statement | Line |
|---|---|
| `lane_tag`: waiting scalar `i`'s tag sits in lane $4i+3$. | 606 |
| `lastBlock_tag_nonzero`: a valid nonempty queue gives a block with some lane $4j+3 \ne 0$, $j<4$. | 613 |
| `group_start_block`: after any prover move (read, commitment's two halves, or nonce absorption), the queue is valid and nonempty, and the block has a nonzero tag lane. | 659 |
| `group_start_squeeze` (671), `group_start_nonce` (678): the first permutation of the group is the next squeeze's, or the grind's own, on exactly that block. | |
| `boundary_cases` (191), `leanVmVerifierProgram_starts_with_read` (694), `no_group_at_nil` (701): `Boundary []` starts no group, because the verifier's first move is a read. | |

**Why this matches my counters:** the "empty-buffer message starts" I found (11 bus GKR combiners and Keccak's first claim) are not group starts in this sense. They are second messages inside a group.

**Not proved:** a single theorem composing `Boundary h` on an `Ev` history with a run of the sponge. The two halves exist (`boundary_cases` on the history side, `group_start_block` on the sponge side), but the bridge between them is the `PMove` abstraction, stated in prose here, not a Lean statement.

### (c) The step sequence depends on challenges only through rejection

This already holds, and it is `fits_verifyExecution_ret` (`Sound/SkelFull.lean`, "fits_verifyExecution_ret"). I wrapped it:

| Statement | Line |
|---|---|
| `fits_leanVmVerifierProgram`: along every history on which `leanVmVerifierProgram` returns, `decSizes` of the first `skSizes.length` events (8 reads) gives `a`, and the history performs `skSizes ++ skBodyFull a.1 a.2`: each event is a read, a challenge, a grind of given bits, a commitment of given shape, or an opening at given depth and count. | 716 |
| `same_sizes_same_skeleton`: two returning histories with the same first eight events perform the same operations. | 723 |

**It does not fail anywhere** for returning histories. The skeleton is a function of the announced sizes (eight prover reads) alone. Two caveats, neither a failure:
- It is a statement about histories on which the verifier returns. A rejecting run (`fail`) has no skeleton claim; that is the "only through rejection" in your wording.
- The operations include query positions via `opFits`, so *which leaves are opened* does depend on challenges, as it should. The *kind sequence*, bit counts and shapes do not.

## Not proved, collected

1. The decomposition `h = l₁ ++ [commit]` from reachability alone (L3). It is a hypothesis.
2. The adjacency of the two merged-group pairs in the verifier program (L2). General lemmas only.
3. The composition of `Boundary` with a sponge run on `Ev` histories (L4(b)). The abstraction `PMove`/`SOp` is mine.
4. Anything about the permutation being random: `F` is an arbitrary function throughout.
5. The full `lake build` of `lean_vm`. I built the new module and its import cone only.

## Build

| Step | Time |
|---|---|
| `lake exe cache get` (Mathlib cache, already local) | 3 min |
| Import cone of `EndToEnd.Sound.Theorem`: 565 modules, `lake-build.py --mem 5 --jobs 3` | **36 min 14 s** |
| `SkelFull` and its 13 other modules | 2 min 59 s |
| **`PQBridge`** (`lake-build.py`) | **42 s** in-script, 59.7 s wall |

- Machine: 8 cores, 8 GB, shared with an unrelated Lean job. Peak 3.3 GB committed.
- `lake-build.py` runs `lake build` on the target. I did not run the whole project's `lake build` or `check-all.sh`: they need `regen-guest.sh` (cargo, guest generators) and rebuild the guest's kernel-checked certificates, which `PQBridge`'s imports do not touch.

## Reproduce

```bash
cd work/leanVM-pq-bridge/formal
python3 -I lake-build.py lean_vm LeanVM.Protocol.PQBridge --mem 5 --jobs 3
# axioms
cd lean_vm && lake env lean <file with `#print axioms` for each theorem>
```

Axiom audit output: 52 theorems, axiom lists ⊆ {`propext`, `Classical.choice`, `Quot.sound`}; no `sorryAx`.
