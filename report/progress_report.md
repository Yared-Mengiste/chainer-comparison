# Comparing four engines on the Metamath knowledge base

Which chainer can turn a dataset into useful MeTTa facts as the search grows? We tested whether each engine could load the same Metamath rules, prove a ground fact by modus ponens, and recover the implied links in a chain. [Concepts table](../results/concepts_table.md) · [Benchmark settings](../results/engine_settings.txt)

## Key findings

- Patrick held the full translated KB. On the 10-link chain with 500 rules, putting facts first or enlarging the belief buffer still yielded zero chain pairs. [Load tests](../results/kb_load.md) · [Sensitivity trials](../results/kb_inference.md#sensitivity-to-input-order-and-buffer-size)
- Ben recovered the largest share of implied pairs on the longer flat chains and finished fastest at every tested length. Its interface accepts flat triples and returns Python dictionaries. [Flat-chain results](../results/kb_inference.md#inference-results) · [Output formats](../results/concepts_table.md)
- The May Roman fork loaded the original KB in full. A single `alpha` seed let it propagate facts along the entire chain with `syl`. With the first 100 rules or all 500, its forward call failed while scheduling a derived implication. [Load tests](../results/kb_load.md) · [Seeded forward results](../results/kb_inference.md#inference-results)

## What the engines could represent

All 500 statements carry `no_inverse` and `(STV 1.0 1.0)`. Implication is the outer connective in 457 statements, and 409 contain implications nested at least two levels deep. Renaming variables leaves 458 distinct structures. In particular, `id` and `idi` both encode “from φ conclude φ”, so this encoding loses the distinction between the theorem and the inference rule. [KB profile](../results/kb_profile.txt)

The May Roman fork reads the KB natively. Patrick and the latest Roman both rejected the original syntax at `idi` and used translations for inference. Patrick held all 500 translated sentences, turning multiple premises into successive implications and carrying `no_inverse` as evidence. The latest Roman accepted 396 translated statements, then rejected the free variable in `pm3.24`. Ben accepts flat typed triples. Its chain test used a single two-hop pass over translated `is_a` links. [Load tests](../results/kb_load.md) · [Proofs and translations](../results/kb_inference.md)

The fork accepted all 500 original statements in 7.29 s. Both Roman versions proved `bravo`. The latest Roman's proof names `ax-mp`, as does Patrick's. The fork's proof cites only the supplied `alpha` and `alpha → bravo`. The fork compiles each original link as a rule that can fire when its premise becomes a fact. The earlier driver supplied the links alone and left the agenda empty with `syl` or the first 100 rules. [Native load](../results/kb_load.md) · [Proofs and unseeded trials](../results/kb_inference.md#inference-results)

## What the search returned

Recall is the share of valid indirect endpoint pairs recovered. The table uses `syl` alone for the PeTTa engines and the equivalent ground transitivity test for Ben. Wall time and peak memory are medians of three runs on CPU 0. The adjusted column subtracts each engine's import-only median from its end-to-end wall time. The remainder includes loading and output. [Inference results and raw trials](../results/kb_inference.md)

| Engine | Recall, 5 links | Recall, 10 links | Recall, 20 links | 10-link wall time | 10-link wall − startup | 10-link peak RSS |
|---|---:|---:|---:|---:|---:|---:|
| Patrick | 0.400 | 0.178 | 0.042 | 0.87 s | 0.05 s | 23,888 KiB |
| Roman (latest, translated) | 0.400 | 0.022 | 0.000 | 47.69 s | 3.69 s | 587,300 KiB |
| Roman (May 2026 version, original KB) · unseeded driver | 0.000 | 0.000 | 0.000 | 2.03 s | 0.05 s | 30,016 KiB |
| Roman (May 2026 version, original KB) · fork, seeded facts | 0.000 | 0.000 | 0.000 | 1.73 s | −0.25 s | 30,004 KiB |
| Ben | 0.400 | 0.200 | 0.100 | 0.23 s | 0.05 s | 29,224 KiB |

With `syl`, the seeded fork derived all 5, 10 and 20 successor propositions in 6, 11 and 21 agenda steps respectively. For example, it derived `(kilo)` from `(alpha)` on the 10-link chain. The pair scorer asks which new implications the fork emitted, such as `alpha → kilo`. It emitted zero at each length. The unseeded rows record zero agenda steps. [Seeded 10-link output](../results/runs/roman-fork_10_syl_seeded/1.out) · [Scores and work at every length](../results/kb_inference.md#inference-results)

The latest Roman's 44.00 s startup median accounts for most of its 47.69 s wall time on the 10-link chain. Importing the May fork took 1.98 s on its pinned host. Its seeded 10-link run finished 0.25 s sooner than that separate startup median. Startup medians were 0.82 s for Patrick and 0.18 s for Ben. [Startup measurements](../results/kb_inference.md#startup-overhead) · [Seeded trials](../results/runs/roman-fork_10_syl_seeded/)

Patrick allowed 100 selections, both Roman versions received a budget of 100, and Ben made one pass with a pair cap. The units of search work differ across engines. [Benchmark settings](../results/engine_settings.txt) · [Search strategies](../results/concepts_table.md)

No completed Test B run produced the first-to-last link. Every nonempty baseline set of pairs had precision 1.000. With 100 KB rules, Patrick returned 3, 1 and 6 correct pairs at 5, 10 and 20 links respectively. With 500 rules it returned zero at each length. [Trial scores](../results/inference_trials.tsv)

Patrick's original 10-link, 500-rule trace used the `bravo → charlie` input as evidence and retained all ten input links in the final belief buffer. Neither putting facts first nor raising the belief limit from 100 to 600 recovered a pair, so the input-order and buffer hypothesis was not supported. At 100 rules, putting facts first lost the baseline's one correct pair. A buffer of 600 kept that pair but also emitted `bravo → bravo`, lowering precision to 0.500 at the same 0.022 recall. [Original trace](../results/runs/patrick_10_500/1.out) · [Sensitivity results](../results/kb_inference.md#sensitivity-to-input-order-and-buffer-size) · [Emitted pairs](../results/runs/patrick_10_100_belief600/1.pairs)

## Combinatorial explosion

At a fixed 10 links, the latest Roman created 106 search rows with `syl` alone and 1,010 with 100 KB rules. At every tested length with 100 rules it exhausted its budget of 100 computed rows and returned zero chain pairs. Across `syl` alone, 100 rules and 500 rules, Patrick's distinct non-chain forms rose from 10 to 29 to 30, while correct pairs fell from 8 to 1 to 0 on the same 10-link input. [Search work and other emitted forms](../results/kb_inference.md#inference-results) · [Trial scores](../results/inference_trials.tsv)

With 100 or 500 rules, every seeded May fork run raised `atom_concat/3` during the first agenda step and has no recall score. The five-link traces locate the failure in the agenda key for a newly derived implication containing a free variable. A single original KB assertion, `biid`, reproduced the same error on both the pinned and mainline PeTTa hosts. Grounding its variable let the call finish on both. [Seeded trials](../results/kb_inference.md#inference-results) · [Minimal reproduction and host controls](../results/kb_inference.md#forward-agenda-error)

## Backward endpoint query

Given the specific goal `alpha → kilo`, the May fork found a proof in all three 10-link trials with `syl` alone. It expanded 21 goals and applied each input implication in order, with a median wall time of 2.42 s. The latest Roman returned no answer with either `syl` or the first 100 rules after 100 expansions. [Endpoint trials and full proof](../results/kb_inference.md#backward-endpoint-query)

With the first 100 rules, the fork returned an empty answer after six goals were marked expanded. When it scored open premises of `ax-mp`, `mp2` and `mp2b`, it bound a proposition variable to the internal symbol `CPU`. Processing that subgoal failed. Backtracking left the chain goal `india` pending outside the queue, which emptied with budget remaining. Adding just `ax-mp` to `syl` reproduced the failure. Removing those three rules from the first 100 restored the endpoint proof in all three trials, with 32 expansions. [Queue trace, controls and proofs](../results/kb_inference.md#why-the-fork-stopped-after-six-expansions)

## Limitations

The Metamath KB contains only certain propositional rules, all annotated `(STV 1.0 1.0)`, and no relational data. It does not test uncertain reasoning or data like the real training set. The Roman versions also use different PeTTa hosts. On the fork's pinned host, the upstream smoke suite passed its first two test files and then reached the timeout in the implication-axiom tests. [KB profile](../results/kb_profile.txt) · [Host checks](../results/setup/roman_fork_checks.txt) · [Smoke trials](../results/setup/roman_fork_own_tests.txt)

## Provisional recommendation

For Metamath-style rules, Patrick remains the provisional choice for the next compression trial. It held the full translated KB, emitted MeTTa facts with evidence and recovered more indirect pairs than either Roman version on the longer `syl` chains. Patrick's full-KB runs still recovered zero pairs. The seeded May fork demonstrated fact propagation and its single-rule backward query proved a named endpoint, but its larger forward runs failed before returning scores. For flat factual data like a typical training set, Ben's reasoner is likely the better fit. It had the best recall on the longer flat chains and the fastest end-to-end time at every length. Confirm that fit on a sample of the real training data. [Load tests](../results/kb_load.md) · [Inference and sensitivity results](../results/kb_inference.md)

## Questions for the mentor

- The supplied KB matches the one in `123nol/petta_chainer` byte for byte, and this fork accepts its original syntax. Should we use the fork as the reference for interpreting Metamath proofs? [Hash comparison](../results/setup/roman_fork_checks.txt) · [Native load](../results/kb_load.md)
- Should Ben count as a contender given its flat-triple interface?

**Planned for next week.** Sweep chain length, rule count and search budget on a larger KB subset, then plot recall, search work, wall time and peak memory.
