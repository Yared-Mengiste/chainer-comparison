# Metamath chainer comparison

This benchmark tests whether Patrick's chainer and two versions of Roman's chainer can load a 500-statement Metamath knowledge base and prove a fact by modus ponens (`ax-mp`). It compares the indirect links they derive on chains of 5, 10, and 20 links with those found by Ben's Python reasoner. [Progress report](report/progress_report.md) · [Engine comparison](results/concepts_table.md)

| Engine | Metamath load result | Indirect pairs found on the 10-link chain |
| --- | --- | --- |
| Patrick’s PLN library for PeTTa | Held all 500 translated statements | 8 of 45 |
| Roman (latest, translated) | Accepted 396 translated statements before rejecting `pm3.24` | 1 of 45 |
| Roman (May 2026 version, original KB) | Accepted all 500 original statements | 0 of 45 with seeded facts |
| Ben’s Run 30-NESS Python reasoner | Accepts flat triples only | 9 of 45 |

Patrick and the latest Roman rejected the original input at `idi`. Their translated proofs of `bravo` named `ax-mp`. The May fork read the original KB natively and proved `bravo` directly from the two supplied facts. The chain column uses `syl` alone in forward search for the PeTTa engines and one pass over the same edges as `is_a` triples for Ben. The backward endpoint experiment asks for a single implication. [Load results](results/kb_load.md) · [Inference results](results/kb_inference.md) · [Backward endpoint query](results/kb_inference.md#backward-endpoint-query)

The fork's seeded forward run derived all ten successor propositions. The pair count measures new implications. With the first 100 rules or the full KB the seeded driver raised an agenda-key error before returning a pair score. [Seeded trials](results/kb_inference.md#inference-results) · [Minimal reproduction](results/kb_inference.md#forward-agenda-error)

## Check a recorded result

From the repository root, use Python 3 to inspect the knowledge base and score Patrick’s saved 10-link trial. Both commands use the standard library.

```sh
python3 kb_profile.py data/metamath_axioms.metta
python3 chain_tools.py score 10 results/runs/patrick_10_syl/1.pairs
```

The scorer excludes the input links and counts each derived pair once. For example, `alpha → bravo` and `bravo → charlie` imply the new pair `alpha → charlie`. All eight pairs Patrick emitted in this trial were correct, giving precision 1.000 and recall 0.178. [Saved score](results/runs/patrick_10_syl/1.score)

## Run Ben on a five-link chain

Install NumPy in a Python virtual environment, then pass the translated chain to the adapter. The JSON output contains four derived `is_a` triples, including `alpha is_a charlie`, and an empty `refused` object.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install numpy
python tests/ben_chain.py tests/translated/ben/chain_5.json
```

## Reproduce the benchmark

The full suite uses Linux with CPU 0 available, `taskset`, `timeout`, and GNU time at `/usr/bin/time`. For the PeTTa engines, install SWI-Prolog with Janus support and put `swipl` on `PATH`. Each case runs three times with a 300-second limit per trial. The report gives median wall time and peak memory. [Pinned revisions and setup](chainers/VERSIONS.md) · [Recorded environment](results/env.txt)

Start in a fresh checkout dedicated to the rerun, with the NumPy environment active. The runner requires a new directory for each case, so move the published trials and scores aside once before running the stages.

```sh
git submodule update --init
mkdir results/published
mv results/runs results/inference_trials.tsv results/published/

python tests/prepare.py load
python tests/prepare.py inference
python tests/run_suite.py raw
python tests/run_suite.py translated
python tests/run_suite.py inference
python tests/run_suite.py sensitivity
python tests/run_suite.py startup
python tests/run_suite.py fork-load
python tests/run_suite.py fork-inference
python tests/run_suite.py fork-seeded
python tests/run_suite.py backward-endpoint
python tests/score_runs.py
```

Use `python tests/run_suite.py fork-agenda-error` to reproduce the forward error on both host commits, and `python tests/run_suite.py fork-backward-diagnostics` for the backward queue traces and rule controls. [Host comparison](results/kb_inference.md#forward-agenda-error) · [Backward diagnostics](results/kb_inference.md#why-the-fork-stopped-after-six-expansions)

The inference stage checks the translated load results before attempting the 100- and 500-rule cases. The sensitivity stage varies Patrick’s input order and belief buffer size. The startup stage times imports alone. Each run directory contains the command, engine output (`*.out`), and GNU time measurements (`*.time`). [Raw trials](results/runs/) · [Per-trial scores](results/inference_trials.tsv)
