# Benchmark versions

| Component | Revision used |
|---|---|
| Patrick's `lib/lib_pln.metta` and PeTTa host | [trueagi-io/PeTTa at ee5cacb](https://github.com/trueagi-io/PeTTa/tree/ee5cacb6a6ecdd554a1c773aaf47e9a0f8a5af0f) |
| Roman's PeTTaChainer | [rTreutlein/PeTTaChainer at 33cca34](https://github.com/rTreutlein/PeTTaChainer/tree/33cca3436747b94402a7f83f245c3aec43322ddf) |
| Roman's PeTTa host | [rTreutlein/PeTTa, pr/compact-datatypes at 3681b9b](https://github.com/rTreutlein/PeTTa/tree/3681b9baa28d005dfbad21ad9b5d46b243b1e323) |
| Roman (May 2026 version, original KB) | [123nol/petta_chainer at b1678e97c4498b376b91e8cce215f5ab0398ddef](https://github.com/123nol/petta_chainer/commit/b1678e97c4498b376b91e8cce215f5ab0398ddef) |
| PeTTa host for `roman-fork` | [trueagi-io/PeTTa, import-overhaul at 8c143dc727ac8b33e685af1866b697ff3265412e](https://github.com/trueagi-io/PeTTa/commit/8c143dc727ac8b33e685af1866b697ff3265412e) |
| Ben's reasoner | Supplied Run 30-NESS CPU extraction. File and source notebook SHA-256 digests are in [env.txt](../results/env.txt). |

From a fresh checkout run `git submodule update --init`. The original direct clones failed DNS lookup. The shallow checkouts used here came from GitHub's HTTPS Git upload-pack service and passed `git fsck --connectivity-only`. The superproject records their exact Git objects.

The three original checkout revisions match their superproject pins. During the original setup the workspace mounted the parent `.git/config` read-only, which blocked local URL registration by `git submodule init`. [Git diagnostic](../results/setup/submodule_init.txt)

The MeTTa runs use the public MeTTa entry points through each host's `run.sh`. Install SWI-Prolog with Janus support (the run used 11.0.2) and Python. For Ben, use a Python environment with NumPy (the run used Python 3.12.13 and NumPy 2.5.4). The supplied notebook is reference material. [Machine and version output](../results/env.txt)

On this Ubuntu host, the SWI-Prolog stable PPA's `swi-prolog-nox_11.0.2-2-g88f07ec2e-resoluteppa2_amd64.deb` and Ubuntu's `libossp-uuid16_1.6.6-1_amd64.deb` were unpacked into `.runtime/` with `dpkg-deb -x`. The launcher also works with `swipl` on PATH. [SWI packages](https://ppa.launchpadcontent.net/swi-prolog/stable/ubuntu/pool/main/s/swi-prolog/)

Roman's lockfile points at a local PeTTa directory. Its development notes identify the compact-datatypes branch. The upstream host and the fork's `pettachainer-runtime-main-4` failed the startup check. The pinned compact-datatypes host passed Roman's `test_chainer_add_atom.metta`. [Dependency notes](roman/docs/agent_workflow.md) · [Smoke-test output](../results/setup/)

The May chainer code comes from Roman's May 26 commit `14ee7cd`. The fork's June 9 HEAD matches the requested `b1678e9`. Its axiom file has the same SHA-256 as the benchmark KB. Outside the Metamath and test directories the complete diff comments out two lines, `use-module! assoc` and `use-module! heaps`. [Hashes and scoped diff](../results/setup/roman_fork_checks.txt)

The fork's README names `patham9/PeTTa`, which redirects to `trueagi-io/PeTTa`. Its lockfile specifies a local checkout. The host's default HEAD and the last mainline revision before the fork's HEAD both failed every upstream smoke file. The benchmark pins the host's import-order fix, which recompiles callers when their referenced functions are defined later. Run the upstream suite with `python3 tests/run_suite.py fork-smoke` in a fresh results directory. [Host selection](../results/setup/roman_fork_checks.txt) · [Smoke output](../results/setup/roman_fork_own_tests.txt)

On the pinned host, all three smoke trials passed the modus-tollens and disjunctive-syllogism files, then timed out during `test_implication_axioms.metta`. The 300 s limit applied to the whole upstream script. Its remaining files have no verdict on this host. [Suite output](../results/setup/roman_fork_own_tests.txt) · [Per-file output and timings](../results/runs/roman-fork_own_tests_8c143dc/)
