# Apparatus Route 1.2.0

[Agent Skill](skill/SKILL.md) · [Mechanism interface](skill/references/mechanisms.md) · [Source-data interface](skill/references/charts.md) · [Actual quality review](review/QUALITY_REVIEW.md)

A runnable, source-grounded Skill for editable apparatus, workflows, mechanism networks,
source-data charts and preservation of existing drawings. This version adds typed named-port
connections, workbook-to-plot cell lineage and protected-region pixel checks. No model API or GPU is required.
The historical `main` and `v1.1-quality` branches are preserved.

## Actual works, not only feature checks

![Published mechanism, initial draft and revised overview](review/nfkb-comparison.png)

![Same actual data, frozen earlier helper and revised helper](review/chart-helper-comparison.png)

![Four original source-data panels and redraws](review/data-comparison.png)

![Existing project SVG and title-only edit](review/edit-comparison.png)

[Comparison PDF](review/comparisons.pdf) · [Editable examples](preview/) · [Scope, sources and remaining gaps](review/QUALITY_REVIEW.md)

These are scoped qualitative examples and deterministic helper comparisons, not official
case results or independently measured Agent gain. The paper's kinetic figure is more complete;
its chart timing bands and fitted calibration curve are not reproduced. Original CC BY works
are credited on each comparison and in the review. Do not mistake cleaner layout for complete scientific coverage.

## Run

Use Python 3.10+ with Cairo, Poppler and DejaVu/Noto fonts as described in
[runtime dependencies](skill/references/runtime.md). Install the optional rendering/data dependencies:

```bash
python -m pip install -r skill/requirements.txt
python -B skill/examples/network_demo.py --out /tmp/network-demo
python -B validation/reproduce_examples.py --out /tmp/apparatus-route-examples
```

The second command is a small explicitly synthetic API example. The third downloads three
published source files (about 7.3 MB), verifies their recorded hashes, then regenerates the
paper-based mechanism overview, four actual-data charts and local title edit. You may use
`--sources-dir PATH` to provide those exact source files offline. It writes only under `--out`.
Author-specified layouts and source readings are provided transparently under `validation/`;
this command is not an automatic paper-understanding benchmark.

Only `skill/` is the installable runtime package. Public comparison figures, development
specifications and paper reading notes are deliberately outside it. No private session,
credentials, hidden cases or prepared official answers are included.
