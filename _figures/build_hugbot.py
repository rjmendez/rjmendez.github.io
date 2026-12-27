"""Build every Hugbot5000 post figure (light + dark) into images/hugbot/.

python _figures/build_hugbot.py            # all
python _figures/build_hugbot.py hug_p03    # only modules whose name starts with this
"""
from __future__ import annotations

import importlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from hugfig import ROOT  # noqa: E402


def main(prefix: str = "") -> None:
    for mod in sorted(HERE.glob("hug_p*.py")):
        if prefix and not mod.stem.startswith(prefix):
            continue
        m = importlib.import_module(mod.stem)
        for out in m.build():
            print(Path(out).relative_to(ROOT))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
