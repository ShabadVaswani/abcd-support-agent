"""Regenerate notebooks/sprint-01-data-foundations/01_download_abcd.ipynb."""

import json
from pathlib import Path

OUT = Path("notebooks/sprint-01-data-foundations/01_download_abcd.ipynb")

cells = []


def _lines(text):
    parts = text.strip("\n").split("\n")
    return [p + "\n" for p in parts[:-1]] + [parts[-1]]


def md(text):
    cells.append({"cell_type": "markdown", "metadata": {}, "source": _lines(text)})


def code(text):
    cells.append(
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": _lines(text),
        }
    )


md("""
# 01. Download and load ABCD

**Objective.** Get the ABCD corpus onto disk, load it into memory, and confirm
what you loaded matches what the paper claims. By the end you will know the
shape of a conversation and where its labels live.

### Requirements

| | |
|---|---|
| GPU | not needed |
| RAM | about 500MB while the JSON is parsed |
| Download | 37MB gzipped, roughly 250MB decompressed |
| Time | 2 to 5 minutes, mostly the download |
| Runs on | your laptop, or Colab |

### How this works

Cells marked `# FIX ME` contain exactly one deliberate bug. Read the objective
above the cell, work out what is wrong, fix it, run it. Cells marked
`# runs as-is` are given to you.

Every bug here is one that happens to working engineers. None of them are
typos. Each cell that can fail ends in an assertion that tells you what was
expected and what it got, so you are debugging from evidence rather than
guessing.

Nothing imports from the project package, so this notebook works on its own in
Colab.
""")

md("""
## Step 1, imports

Standard library only. `gzip` because the corpus ships compressed, `urllib` so
there is nothing to install, `Counter` for the tallies later.
""")

code("""
# runs as-is
import gzip
import json
import sys
import urllib.request
from collections import Counter
from pathlib import Path

print(f"python {sys.version.split()[0]}")
""")

md("""
## Step 2, decide where data goes

This has to work in two places. Locally the repo root holds a `data/`
directory; in Colab there is no repo, so anything relative to the working
directory will do.

Walking up to find a marker file is the usual trick, and `pyproject.toml`
marks the repo root here.
""")

code("""
# runs as-is
def find_data_dir() -> Path:
    \"\"\"Return the data/raw directory, creating it if needed.

    Walks up from the working directory looking for pyproject.toml. If it is
    not found (Colab, or a stray .ipynb), falls back to ./data/raw.
    \"\"\"
    for candidate in [Path.cwd(), *Path.cwd().parents]:
        if (candidate / "pyproject.toml").exists():
            data_dir = candidate / "data" / "raw"
            break
    else:
        data_dir = Path.cwd() / "data" / "raw"

    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir


DATA_DIR = find_data_dir()
ARCHIVE = DATA_DIR / "abcd_v1.1.json.gz"
EXPECTED_MB = 37

print(f"data dir: {DATA_DIR}")
print(f"target:   {ARCHIVE.name}, expecting about {EXPECTED_MB}MB")
""")

md("""
## Step 3, download the corpus

The file lives in the ASAPP repo at `data/abcd_v1.1.json.gz`.

There is a bug below and it costs people real time, because **the download
will not report an error**. No exception, no failed status. The assertion at
the bottom is the only thing standing between you and a confusing failure
three cells later.

Two hints. GitHub serves the same file through two different hostnames, and
only one of them sends you the bytes. And when the assertion fires, read what
it prints before changing anything.
""")

code("""
# FIX ME
URL = "https://github.com/asappresearch/abcd/blob/master/data/abcd_v1.1.json.gz"


def is_gzip(path: Path) -> bool:
    \"\"\"True if the file starts with the gzip magic number, 1f 8b.

    Every format has a magic number: PNG starts with 89 50 4e 47, PDF with
    %PDF, ZIP with PK. Checking it is how you find out what a file really is
    rather than trusting its extension.
    \"\"\"
    if not path.exists():
        return False
    with open(path, "rb") as f:
        return f.read(2) == b"\\x1f\\x8b"


# Note what the cache check asks. "Is a file here" and "is a usable file here"
# are different questions, and caching on the first is how one bad download
# poisons every later run.
if is_gzip(ARCHIVE):
    print(f"already have a valid archive: {ARCHIVE.stat().st_size / 1e6:.1f}MB")
else:
    if ARCHIVE.exists():
        print(f"discarding {ARCHIVE.stat().st_size:,} bytes of junk at {ARCHIVE.name}")
        ARCHIVE.unlink()
    print(f"downloading from {URL.split('/')[2]} ...")
    urllib.request.urlretrieve(URL, ARCHIVE)
    print(f"received {ARCHIVE.stat().st_size:,} bytes")

if not is_gzip(ARCHIVE):
    size = ARCHIVE.stat().st_size
    with open(ARCHIVE, "rb") as f:
        head = f.read(400).decode("utf-8", "replace")
    first_real_line = next((ln.strip() for ln in head.splitlines() if ln.strip()), "(empty)")
    raise AssertionError(
        f"\\n  expected : about {EXPECTED_MB * 1_000_000:,} bytes of gzip"
        f"\\n  got      : {size:,} bytes ({size / 1e6:.2f}MB), not gzip"
        f"\\n  begins   : {first_real_line[:70]}"
        f"\\n\\n  the request succeeded, so the server sent this on purpose."
        f"\\n  what did you actually ask it for?"
    )

print(f"verified: {ARCHIVE.stat().st_size / 1e6:.1f}MB of real gzip")
""")

md("""
## Step 4, decompress and parse

The file is gzipped JSON, so reading it takes two steps: decompress, then
parse. The cell below only does one of them.

Parsing roughly 250MB of JSON takes a few seconds and a few hundred MB of RAM.

When this fails, look closely at which byte the error names. It is the same
byte you were checking for in step 3.
""")

code("""
# FIX ME
with open(ARCHIVE, "rt", encoding="utf-8") as f:
    abcd = json.load(f)

print(f"parsed a {type(abcd).__name__} from {ARCHIVE.stat().st_size / 1e6:.0f}MB of gzip")
""")

md("""
## Step 5, look at the top level

Before counting anything, find out what you are holding. Guessing the shape of
an unfamiliar dataset is how you end up with confident, wrong numbers.

The cell below assumes a shape it did not check. Make it print what is
actually there.
""")

code("""
# FIX ME
print(f"type:   {type(abcd).__name__}")
print(f"length: {len(abcd)}")
print(f"inside: {abcd[0]}")

assert set(abcd) == {"train", "dev", "test"}, f"unexpected top level: {sorted(abcd)}"
print("\\nthree splits, as expected")
""")

md("""
## Step 6, count the conversations

The ABCD paper reports 10,042 conversations. Confirm it, and see how they
divide across the three splits.

Both numbers below are wrong, and for the same underlying reason. Fixing one
should tell you how to fix the other.
""")

code("""
# FIX ME
total = len(abcd)

per_split = {}
for split in abcd:
    per_split[split] = len(split)

for name, count in per_split.items():
    print(f"  {name:>5}: {count:>6,}")
print(f"  {'total':>5}: {total:>6,}")

assert total == 10042, (
    f"\\n  expected : 10,042 conversations"
    f"\\n  counted  : {total:,}"
    f"\\n\\n  iterating a dict gives you its keys, not its values."
    f"\\n  what did you want the length of?"
)

assert sum(per_split.values()) == total, (
    f"\\n  the three splits sum to {sum(per_split.values()):,}"
    f"\\n  but the total says {total:,}"
    f"\\n\\n  same mistake as above, one line further down."
)
print("\\nmatches the published count")
""")

md("""
## Step 7, one conversation

Now look at a single record. Four keys, and the labels you will hide in
notebook 04 live inside `scenario`.
""")

code("""
# runs as-is
convo = abcd["train"][0]

print(f"keys:     {list(convo)}")
print(f"convo_id: {convo['convo_id']}")
print(f"flow:     {convo['scenario']['flow']}")
print(f"subflow:  {convo['scenario']['subflow']}")
print(f"turns:    {len(convo['original'])}")
print()
print("first six turns as typed:")
for speaker, text in convo["original"][:6]:
    print(f"  {speaker:>8}: {text}")
""")

md("""
## Step 8, find the action turns

ABCD has three speakers, not two. Alongside `customer` and `agent` there is
`action`, and those turns are tool calls with their arguments recorded.

This is the reason this dataset was chosen. In Sprint 4 you build tools like
`pull-up-account` and `verify-identity`. Here they are already annotated, turn
by turn, with the values they were called with.

The `targets` list on each delexed turn is
`[subflow, next_step, action, values, utterance_id]`.
""")

code("""
# runs as-is
for turn in convo["delexed"]:
    if turn["speaker"] == "action":
        subflow, next_step, action, values, _ = turn["targets"]
        print(f"  turn {turn['turn_count']:>2}  {action:<18} values={values}")
        print(f"           text: {turn['text']}")

print()
print("speakers in this conversation:")
for speaker, n in Counter(t["speaker"] for t in convo["delexed"]).most_common():
    print(f"  {speaker:>8}: {n}")
""")

md("""
## Step 9, how big is the label space

Every conversation carries two labels: a coarse `flow` and a fine `subflow`.
The size of the fine label set decides how hard classification will be in
Sprint 7, so count it.

One of the two lines below reads the wrong field. The first assertion will
pass either way; the second is the one that catches it.

Once it passes, look hard at the number. The ABCD paper says 55.
""")

code("""
# FIX ME
flows = Counter(c["scenario"]["flow"] for split in abcd.values() for c in split)
subflows = Counter(c["scenario"]["flow"] for split in abcd.values() for c in split)

print(f"flows:    {len(flows):>3}")
print(f"subflows: {len(subflows):>3}")
print()
print("most common subflows:")
for label, count in subflows.most_common(8):
    print(f"  {label:<32} {count:>5}")

assert len(flows) == 10, f"expected 10 flows, found {len(flows)}"

assert len(subflows) > len(flows), (
    f"\\n  subflow is the finer of the two labels, so there has to be more of"
    f"\\n  them than there are flows."
    f"\\n\\n  counted {len(subflows)} subflows against {len(flows)} flows, which means"
    f"\\n  both lines are reading the same field."
)
print(f"\\n{len(subflows)} subflows across {len(flows)} flows")
""")

md("""
## Step 10, why the number is not 55

You counted 96 subflows. The paper says 55. Neither is a mistake, and the gap
matters more than it looks.

The ontology lists 4 subflows under `single_item_query`, one per product:
`boots`, `jacket`, `jeans`, `shirt`. The data does not use those. It records
the individual FAQ question that was asked, so `boots_how_1` through
`boots_other_4`. The same happens to `storewide_query`, which becomes
`membership_1`, `policy_2` and so on.
""")

code("""
# runs as-is
by_flow = {}
for split in abcd.values():
    for c in split:
        by_flow.setdefault(c["scenario"]["flow"], set()).add(c["scenario"]["subflow"])

faq_flows = {"single_item_query", "storewide_query"}

print(f"{'flow':<24}{'subflows':>10}")
for flow in sorted(by_flow):
    marker = "  <- FAQ" if flow in faq_flows else ""
    print(f"  {flow:<22}{len(by_flow[flow]):>8}{marker}")

faq = sum(len(v) for f, v in by_flow.items() if f in faq_flows)
task = sum(len(v) for f, v in by_flow.items() if f not in faq_flows)

print()
print(f"  {task:>3} task subflows across {len(by_flow) - len(faq_flows)} flows")
print(f"+ {faq:>3} FAQ question ids across {len(faq_flows)} flows")
print(f"= {task + faq:>3} distinct values in scenario.subflow")
""")

md("""
### What to do about it

There is a decision here, and it is yours rather than something the dataset
answers for you.

Train a classifier on raw `scenario.subflow` and you get 96 classes, half of
them individual FAQ questions rather than intents. `boots_how_1` and
`boots_how_2` are two phrasings of "how do I care for these boots". Asking a
model to separate them is asking it to do retrieval while calling it
classification.

Collapse the two FAQ flows back to their flow label and you get 48 task
subflows plus 2 FAQ classes. That matches how a real router works: FAQ traffic
goes to retrieval, task traffic goes to an agent that can act.

Nothing needs deciding today. Notebook 04 does, because the sample you draw
depends on which label set you stratify over.
""")

md("""
## What you have now

The corpus is on disk, parsed, and checked against its published counts. You
know that a conversation carries its labels in `scenario.flow` and
`scenario.subflow`, that `original` is raw text while `delexed` is normalised
and annotated, and that `action` turns are tool calls.

Three things worth carrying forward.

The download bug was not a typo. `github.com/.../blob/...` returns a web page
with HTTP 200, so nothing looks wrong until decompression fails somewhere
else. When you fetch a file programmatically, check what arrived rather than
whether the request succeeded.

Step 6 was wrong in a way that still looked plausible. Three splits and a
handful of conversations each is a number you could believe, and without the
assertion you would have carried it into notebook 04 and drawn a useless
sample.

Step 10 is the one to remember. The paper says 55 subflows, the data holds 96,
and both are honest. Documentation tells you what a dataset was designed to
contain. Only the data tells you what it does contain, and counting it took
one line.

Next, `02_explore`: turn-count distributions, how balanced those 96 labels
really are, and what separates an easy conversation from a hard one.
""")

nb = {
    "cells": cells,
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.11"},
    },
    "nbformat": 4,
    "nbformat_minor": 5,
}

OUT.write_text(json.dumps(nb, indent=1), encoding="utf-8")
n_fix = sum(1 for c in cells if c["cell_type"] == "code" and "FIX ME" in c["source"][0])
print(f"wrote {OUT} ({len(cells)} cells, {n_fix} with bugs)")
