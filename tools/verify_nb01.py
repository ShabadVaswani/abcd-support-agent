"""Apply the fixes cumulatively and confirm the notebook stops at each next bug.

Checks that every planted bug actually fires, and that the message it prints
names the problem rather than leaving you guessing.
"""

from pathlib import Path

import nbformat
from nbclient import NotebookClient
from nbclient.exceptions import CellExecutionError

NB = Path("notebooks/sprint-01-data-foundations/01_download_abcd.ipynb")
ARCHIVE = Path("data/raw/abcd_v1.1.json.gz")

FIXES = [
    ("step 3 url",
     "https://github.com/asappresearch/abcd/blob/master/data/abcd_v1.1.json.gz",
     "https://raw.githubusercontent.com/asappresearch/abcd/master/data/abcd_v1.1.json.gz"),
    ("step 4 gzip",
     'with open(ARCHIVE, "rt", encoding="utf-8") as f:',
     'with gzip.open(ARCHIVE, "rt", encoding="utf-8") as f:'),
    ("step 5 keys",
     'print(f"inside: {abcd[0]}")',
     'print(f"inside: {list(abcd)}")'),
    ("step 6 total",
     "total = len(abcd)",
     "total = sum(len(v) for v in abcd.values())"),
    ("step 6 loop",
     "per_split[split] = len(split)",
     "per_split[split] = len(abcd[split])"),
    ("step 9 field",
     'subflows = Counter(c["scenario"]["flow"] for split in abcd.values() for c in split)',
     'subflows = Counter(c["scenario"]["subflow"] for split in abcd.values() for c in split)'),
]


def run_with(n_fixes):
    nb = nbformat.read(NB, as_version=4)
    for label, old, new in FIXES[:n_fixes]:
        for cell in nb.cells:
            if cell.cell_type == "code" and old in cell.source:
                cell.source = cell.source.replace(old, new)
                break
    client = NotebookClient(nb, timeout=900, kernel_name="python3",
                            resources={"metadata": {"path": str(Path.cwd())}})
    try:
        client.execute()
        return None
    except CellExecutionError as exc:
        return str(exc)


for n in range(len(FIXES) + 1):
    label = "nothing fixed" if n == 0 else f"after '{FIXES[n-1][0]}'"
    if n <= 1 and ARCHIVE.exists():
        ARCHIVE.unlink()  # force the download path for the URL bug

    err = run_with(n)
    print("=" * 68)
    print(f"{n} fixes applied ({label})")
    print("=" * 68)
    if err is None:
        status = "runs clean" if n == len(FIXES) else "PROBLEM: no bug fired"
        print(f"  {status}\n")
        continue

    etype = err.strip().splitlines()[-1][:100]
    body = [ln for ln in err.strip().splitlines() if ln.strip()][-9:]
    print("  " + "\n  ".join(body[-9:]) + "\n")
