"""Usage: python tests/measure.py NEW_CASE COMMAND [ARGS ...], from the repo root."""

import json
import os
from pathlib import Path
import re
import statistics
import subprocess
import sys


RUNS = Path("results/runs")
REPEATS = 3


def measure(case, command):
    dest = RUNS / case
    dest.mkdir(parents=True)
    env = dict(os.environ, LC_ALL="C.UTF-8", PYTHONHASHSEED="0", OMP_NUM_THREADS="1",
               OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1",
               PETTA_LOAD_CACHE=str(Path(".runtime/load-cache").resolve()))
    args = ["taskset", "-c", "0", "timeout", "300", *command]
    (dest / "command.json").write_text(json.dumps(args) + "\n")
    for trial in range(1, REPEATS + 1):
        env["BENCH_TRIAL_PREFIX"] = str((dest / str(trial)).resolve())
        with (dest / f"{trial}.out").open("wb") as output:
            run = subprocess.run(["/usr/bin/time", "-v", "-o", dest / f"{trial}.time", *args],
                                 stdin=subprocess.DEVNULL, stdout=output,
                                 stderr=subprocess.STDOUT, env=env)
        print(f"{case} trial {trial} exit {run.returncode}", flush=True)


def summary(case):
    times, memory, statuses = [], [], []
    for trial in range(1, REPEATS + 1):
        raw = (RUNS / case / f"{trial}.time").read_text()
        elapsed = re.search(r"Elapsed .*?: ([\d:.]+)", raw).group(1)
        seconds = 0.0
        for part in elapsed.split(":"):
            seconds = seconds * 60 + float(part)
        times.append(seconds)
        memory.append(int(re.search(r"Maximum resident set size \(kbytes\): (\d+)", raw)[1]))
        statuses.append(int(re.search(r"Exit status: (\d+)", raw)[1]))
    return statistics.median(times), statistics.median(memory), statuses


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    measure(sys.argv[1], sys.argv[2:])
