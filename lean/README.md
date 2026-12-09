# Lean bridge: PQBridge.lean

One new Lean file for leanVM, `formal/lean_vm/LeanVM/Protocol/PQBridge.lean` (1664 lines), carried as three commits on top of leanVM `ca09ce81`. It connects leanVM's classical "doom certificate" to the definitions of round-by-round knowledge soundness in CDHZ (obligation O5 of the draft). Nothing else in leanVM is touched and nothing imports the file.

- Base commit: https://github.com/leanEthereum/leanVM/commit/ca09ce81eb76dde37b5dbd1ddff0e8d75db8d8bf
- Branch on the fork: https://github.com/aryaethn/leanVM/tree/pq-bridge
- Permalink to the file at the branch tip (`fa8ac52eba602f13874bc84b629cae4094363dcb`): https://github.com/aryaethn/leanVM/blob/fa8ac52eba602f13874bc84b629cae4094363dcb/formal/lean_vm/LeanVM/Protocol/PQBridge.lean
- Patch series (3 commits, `git format-patch`): [pq-bridge.patch](pq-bridge.patch)
- Commits: `b5859d3a7a` (L2, L3, L4), `7895f7c4b3` (L6, L7), `fa8ac52eba` (L8)

This is a research branch. It is not offered for merge, and there is no pull request to leanEthereum/leanVM.

## What it proves

Names and line numbers are those of [pq-bridge-report-2.md](../pq-bridge-report-2.md), in `PQBridge.lean` at the tip. L2, L3 and L4 (the first commit) are described in [pq-bridge-report.md](../pq-bridge-report.md).

### L6: the first commitment's history is a return of `readAnnouncedSizes`

| Statement | Line |
|---|---|
| `ReadsOnly` (a program tree with only `ret`, `fail`, `read`) | 749 |
| `ReadsOnly.bind`, `ReadsOnly.after`, `ReadsOnly.commits_nil` | 760-793 |
| `readsOnly_readAnnouncedSizes` | 829 |
| `commitStack_bind_after_cons` | 850 |
| `first_commit_decomp`: a reachable `h ++ [commit ht w W]` with `commits h = []` gives `∃ a, readAnnouncedSizes.after h = some (.ret a)` | 876 |
| `D_at_first_commit'`: the doom predicate holds at the first commitment, with no decomposition hypothesis | 905 |

### L7: every group starts at a block with a nonzero tag lane, against a Lean model of the sponge run

| Statement | Line |
|---|---|
| `Supply`, `evOps`, `evOps_valid` | 923, 930, 937 |
| `runHist`: a Lean definition of the sponge run along a history | 947 |
| `runHist_append`, `runHist_inv` | 954, 1007 |
| `TagLane` | 1081 |
| `group_start_along`: for every reachable `h ≠ []` with `Boundary h`, the run ends with a valid pending queue and the next permutation input has a nonzero tag lane (after a proof of work, the last logged block does) | 1094 |
| `run_read_sponge`, `run_sample_sponge`, `run_grind_sponge`, `run_commit_sponge`: one equation per `Compile.run` clause | 1166-1188 |

### L8: a knowledge state function

| Statement | Line |
|---|---|
| `Pv`, `Wit`, `RelW`, `IsChallenge`, `Good` | 1211, 1215, 1218, 1221, 1228 |
| `extractHist`, `E`, `KState` | 1236, 1248, 1257 |
| `kstate_prover_move`: clause (a), prover moves keep the state at 0 | 1539 |
| `kstate_group`: clause (b), a group moves the state from 0 to 1 with probability at most the certificate's `ε h` | 1608 |
| `accept_not_doomed_of_not_good` (1405), `accept_not_doomed_of_not_good'` (1414), `kstate_accept_escape` (1655): clause (c), accepting without a good candidate is an escape | 1405-1655 |

`KState` differs from the definition first proposed in three places, each forced by a counterexample. They are listed in the section "What L8 changed" of pq-bridge-report-2.md.

## What it does not prove

From the "Not proved" section of pq-bridge-report-2.md:

1. The simulation theorem from `Compile.run` to `runHist` (called L9 in the draft). The link holds clause by clause (the four `run_*_sponge` equations) but is not one theorem.
2. That every full history of the verifier contains a challenge.
3. Anything about `KState` at the empty history.
4. Admissibility of the announced sizes is not part of `RelW` or `Good`.
5. The whole project's `lake build` and `check-all.sh` were not run.

## Checks

- No `sorry`, `admit`, `native_decide`, `unsafe` or `axiom` in the file.
- `#print axioms` on the theorems shows only `propext`, `Classical.choice` and `Quot.sound`. The report states this for 97 theorems; it was run again on 2026-12-09 on every theorem constant of the module and on the 32 results named in the report.
- The build has `warningAsError` on. `lake build LeanVM.Protocol.PQBridge` from `formal/lean_vm` finished with "Build completed successfully (8985 jobs)" on 2026-12-09 (12.8 s wall, with the dependencies already built).

## Apply the patch and build it

The patch only adds the one file. It was built and checked on a tree at leanVM `ca09ce81`, and nowhere else.

```
git clone https://github.com/leanEthereum/leanVM
cd leanVM
git checkout ca09ce81eb76dde37b5dbd1ddff0e8d75db8d8bf
git am /path/to/pq-bridge.patch        # needs user.name and user.email set
cd formal/lean_vm
lake build LeanVM.Protocol.PQBridge
```

Set up the Lean toolchain as described in leanVM's `formal/README.md`. On a clean checkout the import cone has to be built first, which took 36 min 14 s (plus 3 min for `SkelFull`) in the report's run; `PQBridge` itself then builds in about 30 s. The report built it with `python3 -I lake-build.py lean_vm LeanVM.Protocol.PQBridge --mem 5 --jobs 3` from `formal/`.

To use the fork branch instead of the patch:

```
git remote add pqbridge https://github.com/aryaethn/leanVM.git
git fetch pqbridge pq-bridge
git checkout pqbridge/pq-bridge
```

The patch is covered by the MIT licence in [LICENSE-CODE](../LICENSE-CODE). leanVM itself is licensed by its own authors; see its repository.
