# Inference from Metamath rules

Test A asks for `bravo` from `alpha`, `alpha → bravo` and the KB's `ax-mp`. For Test B, a hit means the chainer emitted the implication from the first node to the last. Precision and recall score **all novel ground endpoint pairs** against the transitive closure. A run can derive intermediate pairs and still miss the endpoint. [Source rules and inputs](../tests/) · [Ground truth and scorer](../chain_tools.py)

## Startup overhead

Each startup trial started a fresh process and stopped after import, before reading a benchmark KB or running a query. Patrick and the Roman versions used their inference drivers’ library imports, including the latest Roman’s cached import. Ben’s Python interpreter imported the benchmark adapter and its NumPy dependency. The `startup` and `fork-load` stages use the same runner and three serial trials per engine. Unqualified Roman rows below refer to the latest Roman. [Run commands](../tests/run_suite.py) · [Timing and CPU settings](../tests/measure.py)

| Engine | Import-only wall median (s) | Trials |
|---|---:|---|
| Roman | 44.00 | [raw](runs/roman_startup/) |
| Roman (May 2026 version, original KB) | 1.98 | [raw](runs/roman-fork_startup/) |
| Patrick | 0.82 | [raw](runs/patrick_startup/) |
| Ben | 0.18 | [raw](runs/ben_startup/) |

The May fork used the same native import for startup and inference. Its three import-only processes all exited successfully, with a median peak RSS of 24,616 KiB. [Startup trials](runs/roman-fork_startup/)

The **Approx. reasoning (s)** column gives **approximate reasoning time (wall − startup median)**. The difference includes KB loading and output. At 20 links with `syl`, Roman’s 43.98 s workload median was slightly shorter than its import-only median. The −0.02 s difference reflects variation between independent trials. Startup also accounts for most of the 51.46 s Roman took to reach the first error in the original file. [20-link trials](runs/roman_20_syl/) · [Original-file load](kb_load.md)

## Inference results

| Engine | Test | Links | KB rules | Hit | Wall (s) | Approx. reasoning (s) | Peak RSS (KiB) | Conclusions | Precision | Recall | Longest (hops) | Other forms | Native work | Trials |
|---|---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| Patrick | A | — | ax-mp | Yes | 0.92 | 0.10 | 23,840 | 1 | 1.000 | 1.000 | — | — | 8 selections | [raw](runs/patrick_ax-mp/) |
| Roman | A | — | ax-mp | Yes | 54.35 | 10.35 | 587,284 | 1 | 1.000 | 1.000 | — | — | 100 expansions / 42 created | [raw](runs/roman_ax-mp/) |
| Roman (May 2026 version, original KB) | A | — | ax-mp | Yes | 1.99 | 0.01 | 25,032 | 1 | 1.000 | 1.000 | — | — | 4 goal expansions | [raw](runs/roman-fork_ax-mp/) |
| Ben | A | — | ax-mp | Not expressible | — | — | — | — | — | — | — | — | — | [interface](../chainers/ben_reasoner.py) |
| Patrick | B | 5 | syl | No | 0.82 | 0.00 | 23,864 | 4 | 1.000 | 0.400 | 2 | 5 | 14 selections | [raw](runs/patrick_5_syl/) |
| Patrick | B | 10 | syl | No | 0.87 | 0.05 | 23,888 | 8 | 1.000 | 0.178 | 2 | 10 | 18 selections | [raw](runs/patrick_10_syl/) |
| Patrick | B | 20 | syl | No | 0.84 | 0.02 | 23,852 | 8 | 1.000 | 0.042 | 2 | 20 | 18 selections | [raw](runs/patrick_20_syl/) |
| Patrick | B | 5 | 100 | No | 1.07 | 0.25 | 31,128 | 3 | 1.000 | 0.300 | 4 | 34 | 34 selections | [raw](runs/patrick_5_100/) |
| Patrick | B | 10 | 100 | No | 0.98 | 0.16 | 31,148 | 1 | 1.000 | 0.022 | 2 | 29 | 17 selections | [raw](runs/patrick_10_100/) |
| Patrick | B | 20 | 100 | No | 1.02 | 0.20 | 31,088 | 6 | 1.000 | 0.032 | 2 | 15 | 24 selections | [raw](runs/patrick_20_100/) |
| Patrick | B | 5 | 500 | No | 2.17 | 1.35 | 66,712 | 0 | 0.000 | 0.000 | 0 | 25 | 11 selections | [raw](runs/patrick_5_500/) |
| Patrick | B | 10 | 500 | No | 2.26 | 1.44 | 66,728 | 0 | 0.000 | 0.000 | 0 | 30 | 11 selections | [raw](runs/patrick_10_500/) |
| Patrick | B | 20 | 500 | No | 2.20 | 1.38 | 66,744 | 0 | 0.000 | 0.000 | 0 | 40 | 11 selections | [raw](runs/patrick_20_500/) |
| Roman | B | 5 | syl | No | 57.55 | 13.55 | 580,072 | 4 | 1.000 | 0.400 | 2 | 12 | 38 computed / 34 created | [raw](runs/roman_5_syl/) |
| Roman | B | 10 | syl | No | 47.69 | 3.69 | 587,300 | 1 | 1.000 | 0.022 | 2 | 3 | 100 computed / 106 created | [raw](runs/roman_10_syl/) |
| Roman | B | 20 | syl | No | 43.98 | −0.02 | 587,308 | 0 | 0.000 | 0.000 | 0 | 0 | 100 computed / 112 created | [raw](runs/roman_20_syl/) |
| Roman | B | 5 | 100 | No | 49.75 | 5.75 | 587,276 | 0 | 0.000 | 0.000 | 0 | 0 | 100 computed / 1,010 created | [raw](runs/roman_5_100/) |
| Roman | B | 10 | 100 | No | 49.14 | 5.14 | 587,212 | 0 | 0.000 | 0.000 | 0 | 0 | 100 computed / 1,010 created | [raw](runs/roman_10_100/) |
| Roman | B | 20 | 100 | No | 49.48 | 5.48 | 587,228 | 0 | 0.000 | 0.000 | 0 | 0 | 100 computed / 1,010 created | [raw](runs/roman_20_100/) |
| Roman | B | 5 | 500 requested | Load blocked | — | — | — | — | — | — | — | — | — | [load](runs/translated_roman_500/) |
| Roman | B | 10 | 500 requested | Load blocked | — | — | — | — | — | — | — | — | — | [load](runs/translated_roman_500/) |
| Roman | B | 20 | 500 requested | Load blocked | — | — | — | — | — | — | — | — | — | [load](runs/translated_roman_500/) |
| Roman (May 2026 version, original KB) · unseeded driver | B | 5 | syl | No | 2.19 | 0.21 | 24,692 | 0 | 0.000 | 0.000 | 0 | 0 | 0 agenda steps | [raw](runs/roman-fork_5_syl_agenda/) |
| Roman (May 2026 version, original KB) · unseeded driver | B | 10 | syl | No | 2.03 | 0.05 | 30,016 | 0 | 0.000 | 0.000 | 0 | 0 | 0 agenda steps | [raw](runs/roman-fork_10_syl_agenda/) |
| Roman (May 2026 version, original KB) · unseeded driver | B | 20 | syl | No | 2.03 | 0.05 | 30,064 | 0 | 0.000 | 0.000 | 0 | 0 | 0 agenda steps | [raw](runs/roman-fork_20_syl_agenda/) |
| Roman (May 2026 version, original KB) · unseeded driver | B | 5 | 100 | No | 3.15 | 1.17 | 56,636 | 0 | 0.000 | 0.000 | 0 | 0 | 0 agenda steps | [raw](runs/roman-fork_5_100_agenda/) |
| Roman (May 2026 version, original KB) · unseeded driver | B | 10 | 100 | No | 3.34 | 1.36 | 56,604 | 0 | 0.000 | 0.000 | 0 | 0 | 0 agenda steps | [raw](runs/roman-fork_10_100_agenda/) |
| Roman (May 2026 version, original KB) · unseeded driver | B | 20 | 100 | No | 3.99 | 2.01 | 56,692 | 0 | 0.000 | 0.000 | 0 | 0 | 0 agenda steps | [raw](runs/roman-fork_20_100_agenda/) |
| Roman (May 2026 version, original KB) · unseeded driver | B | 5 | 500 | Forward error | 7.86 | 5.88 | 168,092 | — | — | — | — | — | 0 agenda steps | [raw](runs/roman-fork_5_500_agenda/) |
| Roman (May 2026 version, original KB) · unseeded driver | B | 10 | 500 | Forward error | 8.04 | 6.06 | 168,024 | — | — | — | — | — | 0 agenda steps | [raw](runs/roman-fork_10_500_agenda/) |
| Roman (May 2026 version, original KB) · unseeded driver | B | 20 | 500 | Forward error | 8.03 | 6.05 | 168,196 | — | — | — | — | — | 0 agenda steps | [raw](runs/roman-fork_20_500_agenda/) |
| Roman (May 2026 version, original KB) · fork, seeded facts | B | 5 | syl | No | 1.99 | 0.01 | 30,024 | 0 | 0.000 | 0.000 | 0 | 5 | 6 agenda steps | [raw](runs/roman-fork_5_syl_seeded/) |
| Roman (May 2026 version, original KB) · fork, seeded facts | B | 10 | syl | No | 1.73 | −0.25 | 30,004 | 0 | 0.000 | 0.000 | 0 | 10 | 11 agenda steps | [raw](runs/roman-fork_10_syl_seeded/) |
| Roman (May 2026 version, original KB) · fork, seeded facts | B | 20 | syl | No | 1.66 | −0.32 | 35,920 | 0 | 0.000 | 0.000 | 0 | 20 | 21 agenda steps | [raw](runs/roman-fork_20_syl_seeded/) |
| Roman (May 2026 version, original KB) · fork, seeded facts | B | 5 | 100 | Forward error | 2.29 | 0.31 | 46,924 | — | — | — | — | — | 1 agenda step | [raw](runs/roman-fork_5_100_seeded/) |
| Roman (May 2026 version, original KB) · fork, seeded facts | B | 10 | 100 | Forward error | 2.57 | 0.59 | 49,348 | — | — | — | — | — | 1 agenda step | [raw](runs/roman-fork_10_100_seeded/) |
| Roman (May 2026 version, original KB) · fork, seeded facts | B | 20 | 100 | Forward error | 2.27 | 0.29 | 49,776 | — | — | — | — | — | 1 agenda step | [raw](runs/roman-fork_20_100_seeded/) |
| Roman (May 2026 version, original KB) · fork, seeded facts | B | 5 | 500 | Forward error | 7.98 | 6.00 | 168,036 | — | — | — | — | — | 1 agenda step | [raw](runs/roman-fork_5_500_seeded/) |
| Roman (May 2026 version, original KB) · fork, seeded facts | B | 10 | 500 | Forward error | 5.44 | 3.46 | 168,004 | — | — | — | — | — | 1 agenda step | [raw](runs/roman-fork_10_500_seeded/) |
| Roman (May 2026 version, original KB) · fork, seeded facts | B | 20 | 500 | Forward error | 5.27 | 3.29 | 168,024 | — | — | — | — | — | 1 agenda step | [raw](runs/roman-fork_20_500_seeded/) |
| Ben | B | 5 | is_a translation | No | 0.21 | 0.03 | 29,056 | 4 | 1.000 | 0.400 | 2 | 0 | 4 candidates | [raw](runs/ben_5/) |
| Ben | B | 10 | is_a translation | No | 0.23 | 0.05 | 29,224 | 9 | 1.000 | 0.200 | 2 | 0 | 9 candidates | [raw](runs/ben_10/) |
| Ben | B | 20 | is_a translation | No | 0.30 | 0.12 | 29,112 | 19 | 1.000 | 0.100 | 2 | 0 | 19 candidates | [raw](runs/ben_20/) |

All three May-fork Test A trials returned `(: (rule-proof (no_inverse f_alpha_bravo) (no_inverse f_alpha)) (bravo) (STV 1.0 0.9))` after four goal expansions. The proof uses the supplied implication and fact. It contains no `ax-mp` label. The language spec gives `(query steps kb (: $proof type $tv))`. For forward search, the spec omits the entry point. The fork's public Python method and MeTTa implementation both use `(forward-chain steps kb)` for the default whole-KB agenda. [Test A output](runs/roman-fork_ax-mp/) · [Language spec](../chainers/roman-fork/pettachainer/LANGUAGE_SPEC.md) · [Python method](../chainers/roman-fork/pettachainer/pettachainer.py) · [Forward implementation](../chainers/roman-fork/pettachainer/metta/forward_chainer.metta)

The unseeded Test B driver compiled each original chain implication as a rule. With `syl` or the first 100 rules, the main fact space used to seed the agenda was empty at every length. The single budget-100 call completed with zero agenda steps and zero pairs. With all 500 rules, the driver observed 43 main-space facts before the call. Every forward call exited with `atom_concat/3: Arguments are not sufficiently instantiated` before entering its first agenda step. The full KB had loaded successfully. Times in the error rows run through the failure, and the score cells are empty because the call produced no completed answer set. [Native input and empty agenda](runs/roman-fork_10_syl_agenda/1.out) · [Full-KB failure](runs/roman-fork_10_500_agenda/1.out) · [Load checks](runs/load_roman-fork_500/accepted.tsv)

The fork's forward call returns `true` on completion. The driver captures main-space facts before and after it, and the scorer removes pre-existing forms and input links before calling `chain_tools.py`. Native work counts entries to `forward-step-fact`, where this version spends forward budget, or goals marked expanded by a backward query. An early forward driver returned an unevaluated counter. Its trials are archived separately. To reproduce the scored trials, run `python3 tests/run_suite.py fork-inference` in fresh run directories after `fork-load`, then `python3 tests/score_runs.py`. [Forward driver](../tests/roman-fork-forward.metta) · [Counter](../tests/roman-fork-work.pl) · [Trial scores](inference_trials.tsv) · [Earlier trials](setup/roman-fork-forward-counter/)

The **fork, seeded facts** driver adds one premise, the ground proposition `(alpha)`, alongside the original chain implications. The fork's own two-step example asserts the starting proposition this way. The driver selects that stored fact and calls `forward-chain-from-facts` once with budget 100. With `syl` it derived every successor proposition, including the last, in 6, 11 and 21 agenda steps. It emitted zero new ground implications, giving zero pair recall at all three lengths. The trials with 100 and 500 rules all raised `atom_concat/3: Arguments are not sufficiently instantiated` during the first agenda step and have no pair score. The adjusted times use the same import-only median as the unseeded rows. To reproduce the new rows, run `python3 tests/run_suite.py fork-seeded` in fresh case directories and then `python3 tests/score_runs.py`. [Upstream example](../chainers/roman-fork/pettachainer/metta/metamath/tests/test_two_step_implication_chain.metta) · [Seeded driver](../tests/roman-fork-forward-seeded.metta) · [Links-only control](runs/roman-fork_seed_control/) · [Seeded output](runs/roman-fork_10_syl_seeded/1.out) · [Trial scores](inference_trials.tsv)

Trial IDs ending in `_agenda` use the unseeded fork driver. IDs ending in `_seeded` correspond to “fork, seeded facts”. The latter uses the assertion syntax in the language spec and the selected-facts call exercised by the fork's Python tests. [Trial TSV](inference_trials.tsv) · [Fact syntax](../chainers/roman-fork/pettachainer/LANGUAGE_SPEC.md#fact-syntax) · [Selected-facts API](../chainers/roman-fork/pettachainer/pettachainer.py#L157) · [Upstream API tests](../chainers/roman-fork/tests/test_pettachainer.py)

### Forward agenda error

One original KB assertion, `biid` (statement 257), reproduces the full-KB error without any chain links. The probe imports the fork, asserts `(↔ ($phi) ($phi))` and calls `(forward-chain 100 kb)`. Substituting `(alpha)` for both occurrences of `($phi)` lets the same call finish. Both hosts ran the same probe files with fork commit `b1678e9`. Earlier attempts with the short import name reached only a missing-file error on mainline, so the comparison uses an explicit relative import on both hosts. [Minimal reproduction](../tests/probes/roman-fork-agenda-biid.metta) · [Ground control](../tests/probes/roman-fork-agenda-biid-ground.metta) · [KB statement index](runs/load_roman-fork_500/accepted.tsv) · [Host commits](setup/roman_fork_agenda_hosts.txt) · [Earlier mainline import](runs/roman-fork-mainline_agenda_key_open/)

| PeTTa host | Original `biid` | Ground control |
|---|---|---|
| Pinned `8c143dc` | [3/3 `atom_concat/3` errors](runs/roman-fork_agenda_key_biid/) | [3/3 returned true](runs/roman-fork_agenda_key_biid-ground/) |
| Mainline `ee5cacb` | [3/3 `atom_concat/3` errors](runs/roman-fork-mainline_agenda_key_biid/) | [3/3 returned true](runs/roman-fork-mainline_agenda_key_biid-ground/) |

The fork's `forward-pending-state-key` hashes the agenda scope, fact context and fact type to construct a key prefixed with `fwd_pending_`. With a free variable in that input, SWI-Prolog's `term_hash/2` leaves the hash unbound. The following `atom_concat/3` raises `Arguments are not sufficiently instantiated`. A probe around the native key function logs its failing fact and hash and rethrows the original exception. In the unseeded five-link, 500-rule run the failing fact is `bijust`, already in the KB. With an explicit `alpha` seed the first failing fact is instead a schematic implication derived using `ax-1` at 100 rules and `2a1i` at 500. The seed itself has a valid key. [Fork key construction](../chainers/roman-fork/pettachainer/metta/forward_chainer.metta) · [Trace probe](../tests/probes/roman-fork-agenda-trace.pl) · [Unseeded trace](runs/roman-fork_agenda_key_500_forward/1.out) · [Seeded 100 trace](runs/roman-fork_agenda_key_100_forward-seeded/1.out) · [Seeded 500 trace](runs/roman-fork_agenda_key_500_forward-seeded/1.out)

Mainline also reproduced the error on the original five-link, 500-rule workload, before the first agenda step with the unseeded driver and during that step with the seeded driver. Each outcome repeated in all three trials. Run `python3 tests/run_suite.py fork-agenda-error` in fresh case directories to reproduce the host controls and workload traces. [Mainline unseeded](runs/roman-fork-mainline_agenda_key_500_forward/) · [Mainline seeded](runs/roman-fork-mainline_agenda_key_500_forward-seeded/)

## Sensitivity to input order and buffer size

All rows use the same translated 10-link chain. The original driver passes rules followed by facts as both the initial tasks and the initial beliefs. The facts-first driver reverses those two groups. The larger-buffer driver passes 600 as the belief limit to the same native deriver, preserving the original order and the default selection and task-queue limits. Each row reports medians from three trials. [Original driver](../tests/patrick_derive.metta) · [Facts-first driver](../tests/patrick_factsfirst.metta) · [Larger-buffer driver](../tests/patrick_belief600.metta)

| KB rules | Initial order | Belief limit | Wall (s) | Approx. reasoning (s) | Peak RSS (KiB) | Selections | Input links in final beliefs | Correct / emitted | Precision | Recall | Longest (hops) | Other forms | Trials |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 500 | Rules first | 100 | 2.26 | 1.44 | 66,728 | 11 | 10 | 0 / 0 | 0.000 | 0.000 | 0 | 30 | [raw](runs/patrick_10_500/) |
| 500 | Facts first | 100 | 2.36 | 1.54 | 66,708 | 10 | 0 | 0 / 0 | 0.000 | 0.000 | 0 | 56 | [raw](runs/patrick_10_500_factsfirst/) |
| 500 | Rules first | 600 | 1.94 | 1.12 | 66,664 | 11 | 10 | 0 / 0 | 0.000 | 0.000 | 0 | 31 | [raw](runs/patrick_10_500_belief600/) |
| 100 | Rules first | 100 | 0.98 | 0.16 | 31,148 | 17 | 10 | 1 / 1 | 1.000 | 0.022 | 2 | 29 | [raw](runs/patrick_10_100/) |
| 100 | Facts first | 100 | 0.92 | 0.10 | 31,148 | 10 | 0 | 0 / 0 | 0.000 | 0.000 | 0 | 24 | [raw](runs/patrick_10_100_factsfirst/) |
| 100 | Rules first | 600 | 3.64 | 2.82 | 31,136 | 92 | 10 | 1 / 2 | 0.500 | 0.022 | 2 | 207 | [raw](runs/patrick_10_100_belief600/) |

**The 500-rule results do not support the hypothesis.** Both variants still recovered zero pairs. The original run already retained all ten input links in its final belief buffer. Putting facts first left none of the original links in that buffer at termination. At 100 rules, putting facts first lost the baseline's one correct pair. Raising the buffer retained that pair and added one wrong pair, reducing precision to 0.500 at the same recall. Final-belief counts match the original ground facts and their evidence stamps in each native `BenchResult`. [Trial scores](inference_trials.tsv) · [100-rule larger-buffer pairs](runs/patrick_10_100_belief600/1.pairs)

To reproduce the variants in fresh run directories, use `python tests/run_suite.py sensitivity` and then `python tests/score_runs.py`. The runner requires a new case directory for each measurement.

## Backward endpoint query

Each trial loaded the 10-link chain and asked once for `alpha → kilo` with a backward budget of 100. The latest Roman read its existing translations. The May fork read the original rules and chain. A hit requires the exact requested implication in the returned answers. The table reports medians from three fresh processes. This query measures whether the engine can prove one named goal. Test B measures the set of pairs produced in a forward pass. [Latest Roman query](../tests/roman_endpoint.metta) · [May fork query](../tests/roman-fork-endpoint.metta) · [Runner](../tests/run_suite.py)

| Engine | KB rules | Endpoint (hits/trials) | Expansions | Wall (s) | Peak RSS (KiB) | Trials |
|---|---|---|---:|---:|---:|---|
| Roman (latest, translated) | syl | Not found (0/3) | 100 | 163.09 | 587,160 | [raw](runs/roman_backward_10_syl/) |
| Roman (latest, translated) | 100 | Not found (0/3) | 100 | 204.05 | 579,968 | [raw](runs/roman_backward_10_100/) |
| Roman (May 2026 version, original KB) | syl | Found (3/3) | 21 | 2.42 | 30,040 | [raw](runs/roman-fork_backward_10_syl/) |
| Roman (May 2026 version, original KB) | 100 | Not found (0/3) | 6 | 3.24 | 56,704 | [raw](runs/roman-fork_backward_10_100/) |

The fork proved the endpoint with `syl` loaded by assuming `alpha` and applying each supplied implication in order. All three trials returned the same proof and truth value. With the first 100 rules, which still include `syl`, the fork returned an empty answer after six goal expansions. The latest Roman used 100 expansions in each condition and returned empty answers. Run `python3 tests/run_suite.py backward-endpoint` to reproduce the four cases in fresh run directories. [Source rule labels](runs/load_roman-fork_100/accepted.tsv) · [Native proof](runs/roman-fork_backward_10_syl/1.out)

<details>
<summary>Full native answer from the May fork with syl alone</summary>

```metta
(:
  (rule-proof (no_inverse f_juliett_kilo)
    (rule-proof (no_inverse f_india_juliett)
      (rule-proof (no_inverse f_hotel_india)
        (rule-proof (no_inverse f_golf_hotel)
          (rule-proof (no_inverse f_foxtrot_golf)
            (rule-proof (no_inverse f_echo_foxtrot)
              (rule-proof (no_inverse f_delta_echo)
                (rule-proof (no_inverse f_charlie_delta)
                  (rule-proof (no_inverse f_bravo_charlie)
                    (rule-proof (no_inverse f_alpha_bravo)
                      (ctx proof 2)))))))))))
  (Implication (Premises (alpha)) (Conclusions (kilo)))
  (STV 1.0 0.34867844010000015))
```

</details>

### Why the fork stopped after six expansions

With the first 100 rules, `term-confidence` scored an unbound proposition in a rule premise. Its pattern for an internal `CPU` operation also matched that premise and bound the proposition to the literal symbol `CPU`. The trace records the same term before and after scoring. The waiting rules for this subgoal were `ax-mp`, `mp2` and `mp2b`. When the fork expanded the resulting `(CPU (kb MAIN Nil) …)` goal, `leaf-evidence-for-result` failed on its direct result. [Scoring and waiting rules](runs/roman-fork_backward_open_10_100/1.out) · [Failure trace](runs/roman-fork_backward_choices_10_100/1.out) · [Confidence clauses](../chainers/roman-fork/pettachainer/metta/chainer_utils.metta#L32)

The fork marks a goal expanded before processing its results. On failure Prolog backtracked to an earlier queue, but the stored expansion flags persisted. The trace first shows `india` queued behind the failing goal. On the retried branch `india` was still marked pending in the goal table but had disappeared from the queue. The fork skipped entries already marked expanded and returned an empty answer with six such flags. Its internal step counter starts at 101 for the public budget of 100. The terminal trace reads `(BenchSearch 99 0)`, meaning 99 on the surviving branch's counter and zero queued items. With `syl` alone the queue proceeded from `juliett` to `india` and the rest of the chain. [Queue visits and final goal table](runs/roman-fork_backward_choices_10_100/1.out) · [Single-rule trace](runs/roman-fork_backward_trace_10_syl/1.out) · [Expansion and queue implementation](../chainers/roman-fork/pettachainer/metta/backward_chainer.metta#L278)

Two controls used the same 10 links and endpoint query. Adding just `ax-mp` to `syl` reproduced the premature stop. Removing the three observed waiting rules from the first 100, preserving the other 97 in order, restored the full endpoint proof in every trial. The timings in this diagnostic table include each control's probes. Run `python3 tests/run_suite.py fork-backward-diagnostics` in fresh case directories to reproduce the traces and controls. [Diagnostic runner](../tests/run_suite.py) · [First-100 reference trace](runs/roman-fork_backward_trace_10_100/)

| Rules in the control | Endpoint (hits/trials) | Expanded goals | Wall median (s) | Peak RSS median (KiB) | Trials |
|---|---|---:|---:|---:|---|
| `ax-mp` and `syl` | 0/3 | 4 | 3.00 | 30,016 | [raw](runs/roman-fork_backward_open_10_ax-mp_syl/) |
| First 100 except `ax-mp`, `mp2`, `mp2b` | 3/3 | 32 | 5.74 | 56,940 | [raw and proof](runs/roman-fork_backward_10_without_ax-mp_mp2_mp2b/) |

## Reading the measurements

- Wall time, peak RSS and inference metrics are medians of three independent processes per workload. Wall time covers startup, loading, reasoning and output. The runner pins CPU 0, applies `timeout 300`, sets numerical library thread counts to one and collects Linux peak RSS with `/usr/bin/time -v`. Input generation and scoring occur outside the timer. [Runner](../tests/measure.py) · [Environment](env.txt) · [Trial-level metrics](inference_trials.tsv)
- Test A scores the single requested answer. Patrick and the latest Roman returned a proof involving the KB's `ax-mp` and also found a direct modus ponens route using the two ground facts. Ben has no input term for a standalone proposition or a nested inference schema. [Patrick evidence stamps](runs/patrick_ax-mp/1.out) · [Latest Roman proof](runs/roman_ax-mp/1.out)
- In Test B, each derived ground implication contributes one `head tail` pair, irrespective of proof multiplicity. Input links are excluded. The scorer assigns zero precision to an empty pair set. **Other forms** counts distinct novel expressions outside the pair task, including schematic implications and conjunctions. All native forms are retained in the raw output. For example, run `python chain_tools.py score 10 results/runs/patrick_10_syl/1.pairs` to reproduce one trial's expected, emitted, correct, wrong, missed, precision, recall and longest path. [Extractor](../tests/score_runs.py) · [Example pair file](runs/patrick_10_syl/1.pairs) · [Example score](runs/patrick_10_syl/1.score)
- Patrick’s baseline uses the library's `PLN.Derive` defaults of 100 selections, task queue setting 10 and belief buffer setting 100, with rules preceding facts. The extractor reads the selected tasks and both returned buffers. Internally discarded candidates are outside the observable output. The translation curries multiple premises and retains `no_inverse` as an evidence label. [Driver](../tests/patrick_derive.metta) · [Translations](../tests/translated/patrick/) · [Settings](engine_settings.txt)
- Roman's translation uses `(Prop name)` for each atomic proposition. A first attempt using singleton predicates reached an internal `SkeletonValue` type error. Test A uses a backward query. Test B uses one forward call seeded with the entire KB, including the compiled chain links, with a budget of 100 and the default forward agenda target of 1,000. Native work counts query expansions or computed rows and also shows rows created. Its full-KB cases all require the rule prefix rejected during loading. [Forward driver](../tests/roman_forward.metta) · [Translations](../tests/translated/roman/) · [Earlier input](../tests/probes/roman_singleton_ax_mp.metta) · [Type error](setup/roman_singleton_ax_mp.out) · [Load results](kb_load.md)
- Ben reads the same chain edges as `is_a` triples. Its built-in composition represents the ground transitivity tested by `syl`. Ben loads zero Metamath rules, so a sweep over rule counts has no meaning for this interface. Each run calls the unchanged `derive()` once, with pair cap 400,000, strength floor 0.5, confidence floor 0.25 and type fit floor 0.02. The scorer includes all returned candidates. Each candidate in these runs reached the sanity stage. [Translations](../tests/translated/ben/) · [Adapter](../tests/ben_chain.py) · [Settings](engine_settings.txt) · [Native output](runs/ben_20/1.out)

From the repository root run `python tests/prepare.py inference`, `python tests/run_suite.py inference` and `python tests/score_runs.py` in a NumPy-enabled Python environment after the load stage. Each case directory holds the command, the native output and timing for each trial. Successful chain trials also have a pair list and the output of the supplied scorer.
