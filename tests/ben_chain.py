"""Run the extracted reasoner once on a saved is_a translation."""

import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from chainers.ben_reasoner import Knowledge


if __name__ == "__main__":
    with open(sys.argv[1]) as source:
        records = json.load(source)
    derived, refused = Knowledge(records).derive()
    print(json.dumps({"derived": derived, "refused": refused}, sort_keys=True))
