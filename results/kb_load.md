# Metamath KB load test

Each prefix contains whole statements in source order. Times include startup, library import, reading and validating the file, and output. A time for a failed run measures time to the error. Each cell reports the median of three fresh processes on CPU 0 with a 300 s timeout. Peak RSS is in KiB. Commands, engine output and GNU time reports are preserved for every trial. [Runs](runs/) · [Environment](env.txt)

| Engine and input | First 10 | First 100 | All 500 | 500 wall time | 500 peak RSS | First failure | Needs translation? |
|---|---|---|---|---:|---:|---|---|
| Patrick, original | Error | Error | Error | 1.29 s | 58,072 | 1, `idi` | Yes |
| Roman, original | Error | Error | Error | 51.46 s | 589,628 | 1, `idi` | Yes |
| Ben, original | N/A | N/A | N/A | — | — | Not expressible | Nested implications and rule variables exceed the typed-triple interface |
| Patrick, translated | 10 sentences | 100 sentences | 500 sentences | 1.48 s | 54,452 | — | Native sentence and evidence tuples |
| Roman, translated | 10 accepted | 100 accepted | 396 accepted, then error | 51.53 s | 806,200 | 397, `pm3.24` | Native formulas with explicit proposition symbols |

Patrick's library expects a unary `STV` lookup and lowercase `(stv strength confidence)` values. It rejects the two-argument `STV` in the original input with `function_input_arities(STV,[1])`. Roman implements `compileadd` and rejects the original `Premises` wrapper with `domain_error(rule_syntax, ...)`. Running only `idi` reproduced each failure. The intended historical target of the input syntax remains a mentor question. [Patrick error](setup/first_raw_patrick.out) · [Roman error](setup/first_raw_roman.out)

Patrick's adapter builds a quoted list of native `Sentence` values, gives each source statement independent variable names, carries the source labels as evidence stamps, and checks the length of the returned list. An ordered pair of premises becomes `A → (B → C)` so the chainer can discharge them successively. This classical encoding changes the number of PLN applications. The `no_inverse` label supplies provenance only in this engine. The load test establishes that it can hold the sentences. The inference tests check what it can derive. An earlier unquoted tuple made PeTTa compile the data as an expression. Those exploratory timings are archived separately, including a trial that overlapped a diagnostic. All three final sizes were rerun with quoted data. [Translations](../tests/translated/patrick/) · [Full load](runs/translated_patrick_500/) · [Exploratory runs](setup/patrick_unquoted/)

Roman's translation removes the premise and conclusion wrappers, uses `And` for multiple premises and maps propositional leaves to `(Prop name)`. Each `BenchLoaded` line records the source label and number of compiler additions. All three full runs reached `iman`. The next statement, `pm3.24`, is a negated conjunction containing a free variable. Its ingestion error is `fact_without_free_variables`. The full inference condition cannot start with that prefix. [Translated input](../tests/translated/roman/kb_500.metta) · [Full load and exact error](runs/translated_roman_500/1.out)

The load stages can be repeated with `python tests/prepare.py load`, `python tests/run_suite.py raw` and `python tests/run_suite.py translated` from the repository root. Each run directory contains its argument list, the combined native output in `*.out`, and unmodified `/usr/bin/time -v` output in `*.time`.
