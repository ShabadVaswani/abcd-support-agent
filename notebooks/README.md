# Notebooks

Each notebook states an objective, then hands you code with a deliberate bug
in it. You fix the bug, run the cell, move on. Cells are small on purpose, so
a broken one tells you exactly what broke.

## Layout

```
notebooks/
  support_utils.py                  functions already solved in earlier notebooks
  sprint-01-data-foundations/       load ABCD, clean it, annotate a sample
  sprint-02-retrieval/              chunking, embeddings, hybrid search, reranking
  ...
```

One folder per sprint. Notebooks inside are numbered in run order.

## Conventions

Every cell is tagged in its first comment line:

- `# FIX ME` has exactly one deliberate bug. Read the objective above it,
  work out what is wrong, fix it, run it.
- `# runs as-is` is given to you. Read it, run it, do not change it.

Every notebook opens with a requirements block stating whether it needs a GPU,
how much RAM it wants, how much it downloads, and roughly how long it takes.
Anything needing a GPU says so at the top, before you have invested time in it.

## Running them

Notebooks are self-contained. Nothing imports from `src/abcd_support`, so you
can download a single `.ipynb`, open it in Colab, and it works.

From notebook 02 onward, the first cell pulls `support_utils.py`, which holds
functions you already fixed in earlier notebooks:

```python
!wget -q https://raw.githubusercontent.com/ShabadVaswani/abcd-support-agent/main/notebooks/support_utils.py
from support_utils import load_abcd, normalize_text
```

That file only ever contains solved code. Whatever you are meant to fix today
is written out in full where you can see it.

## Where code ends up

Notebooks lead. When a function stops being interesting to retype it moves
into `support_utils.py`, and when it outgrows that it moves into
`src/abcd_support/`.

## Verification

Notebooks are executed before they ship, using `tools/verify_nb*.py`. Each one
applies the fixes cumulatively and checks two things: that every planted bug
actually fires, and that the fully solved notebook runs clean end to end.

```bash
pip install -e ".[dev]"
python tools/verify_nb01.py
```

This is not ceremony. It has already caught a notebook that cached a failed
download, so fixing the bug correctly still looked wrong, and a bug whose
assertion passed either way, so it never fired at all.
