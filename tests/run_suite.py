"""Run a benchmark stage serially from the repository root."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

from measure import measure, RUNS, REPEATS


def petta(engine, *files):
    return ["sh", "tests/petta.sh", engine, f"tests/load_{engine}.metta", *map(str, files)]


def loads(translated):
    for engine in ("patrick", "roman"):
        for size in (10, 100, 500):
            if translated:
                file = f"tests/translated/{engine}/kb_{size}.metta"
                case = f"translated_{engine}_{size}"
            else:
                file = "data/metamath_axioms.metta" if size == 500 else f"tests/kb_{size}.metta"
                case = f"load_{engine}_{size}"
            measure(case, petta(engine, file))


def load_succeeded(engine, size):
    case = RUNS / f"translated_{engine}_{size}"
    for trial in range(1, REPEATS + 1):
        if "Exit status: 0\n" not in (case / f"{trial}.time").read_text():
            return False
        out = (case / f"{trial}.out").read_text()
        if engine == "patrick":
            accepted = f"(BenchCount rules {size})" in out
        else:
            loaded = [line for line in out.splitlines() if line.startswith("(BenchLoaded ")]
            accepted = len(loaded) == size and all(not line.endswith(" 0)") for line in loaded)
        if not accepted:
            return False
    return True


def inference():
    for engine in ("patrick", "roman"):
        translated = Path("tests/translated") / engine
        query = "tests/patrick_derive.metta" if engine == "patrick" else "tests/roman_ax_mp.metta"
        measure(f"{engine}_ax-mp", petta(engine, translated / "kb_ax-mp.metta",
                                        translated / "ax_mp_facts.metta", query))
    for size in (5, 10, 20):
        measure(f"ben_{size}", [sys.executable, "tests/ben_chain.py", f"tests/translated/ben/chain_{size}.json"])
    for engine in ("patrick", "roman"):
        translated = Path("tests/translated") / engine
        query = "tests/patrick_derive.metta" if engine == "patrick" else "tests/roman_forward.metta"
        for rules in ("syl", 100, 500):
            if isinstance(rules, int) and not load_succeeded(engine, rules):
                print(f"{engine} {rules} blocked during the rule load; see {RUNS}/translated_{engine}_{rules}", flush=True)
                continue
            for size in (5, 10, 20):
                measure(f"{engine}_{size}_{rules}",
                        petta(engine, translated / f"kb_{rules}.metta", translated / f"chain_{size}.metta", query))


def sensitivity():
    translated = Path("tests/translated/patrick")
    for rules in (500, 100):
        for variant in ("factsfirst", "belief600"):
            measure(f"patrick_10_{rules}_{variant}",
                    petta("patrick", translated / f"kb_{rules}.metta", translated / "chain_10.metta",
                          f"tests/patrick_{variant}.metta"))


def startup():
    for engine in ("roman", "patrick"):
        measure(f"{engine}_startup", petta(engine))
    measure("ben_startup", [sys.executable, "-c",
                            "from tests.ben_chain import Knowledge; print(Knowledge.__module__)"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["raw", "translated", "inference", "sensitivity", "startup", "fork-smoke"])
    stage = parser.parse_args().stage
    if stage == "fork-smoke":
        os.environ["PATH"] = str(Path("tests/roman-fork-smoke").resolve()) + os.pathsep + os.environ["PATH"]
        host = subprocess.check_output(["git", "-C", "chainers/roman-fork-petta",
                                        "rev-parse", "--short=7", "HEAD"], text=True).strip()
        measure(f"roman-fork_own_tests_{host}", ["python3", "-u",
                "chainers/roman-fork/pettachainer/metta/metamath/scripts/run_tests.py"])
    elif stage == "inference":
        inference()
    elif stage == "sensitivity":
        sensitivity()
    elif stage == "startup":
        startup()
    else:
        loads(translated=stage == "translated")
