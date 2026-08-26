# Sprint 1, data foundations

Get ABCD onto disk, understand its shape, clean it, and produce a labelled
sample you can defend.

Everything here runs on a laptop. No GPU, no cloud.

| # | Notebook | Objective | Needs |
|---|---|---|---|
| 01 | `01_download_abcd` | Fetch the corpus, load it, confirm it matches the published counts | 40MB download, ~500MB RAM |
| 02 | `02_explore` | Read a full conversation. Turn counts, subflow balance, what an action turn is | none |
| 03 | `03_normalize` | Strip markup, fix the fields ABCD stores as Python reprs, decide what casing survives | none |
| 04 | `04_stratified_sample` | Draw a sample balanced across 55 subflows, hide the labels | none |
| 05 | `05_annotate` | Label that sample yourself against the taxonomy | your time |
| 06 | `06_agreement` | Reveal the gold labels. Accuracy, Cohen's kappa, and which subflows you conflated | none |

## Why this order

Notebook 06 is the point. The five before it exist so that its number means
something.

Annotating blind and then measuring against ASAPP's labels gives you a real
figure on a 55-class problem. That beats annotating unlabelled data, where you
would have no way to know whether your labels were any good. It also shows you
where the taxonomy itself is ambiguous, which matters later: the subflow pairs
you confuse are the ones your Sprint 5 router will confuse too.

## The dataset

[ABCD](https://github.com/asappresearch/abcd), ASAPP, MIT licence. 10,042
human-to-human conversations for one online clothing retailer, 10 flows, 55
subflows.

Structure of a single conversation:

```
convo_id   int
scenario   the ground truth. scenario.flow and scenario.subflow are the
           labels. scenario.personal, .order and .product hold the customer
           and order the conversation refers to
original   [[speaker, text], ...] as typed
delexed    per-turn dicts with normalised text and a targets list:
           [subflow, next_step, action, values, utterance_id]
```

Three speakers, not two. Alongside `customer` and `agent` there is `action`,
and those turns are tool calls with arguments:

```json
{"speaker": "action",
 "text": "account has been pulled up for crystal minh.",
 "targets": ["return_size", "take_action", "pull-up-account", ["crystal minh"], -1]}
```

That is why this dataset was chosen over the alternatives. The tool calls a
support agent needs to make are already annotated, turn by turn.
