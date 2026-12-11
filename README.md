# Apparatus Route

Source-grounded experimental apparatus and research workflow diagrams.
An Agent Skill for Playground challenge `challenge-9034312d` (version 1.0.0).

The exact submission lives in **[skill/](skill/)**; start with [SKILL.md](skill/SKILL.md).
It preserves source claims, named interfaces, flow directions, step dependencies,
editable vectors, original-source edits and real PDF/PNG previews.

![Synthetic demonstration, not an official case](preview/synthetic-apparatus.png)

This illustration is a synthetic interface demonstration, not a physical design
or official benchmark answer. The actual SVG is [editable](preview/synthetic-apparatus.svg).

## Run

Use Python 3.10+ and the optional dependencies in [skill/requirements.txt](skill/requirements.txt).
See [runtime requirements](skill/references/runtime.md) for Cairo, Poppler and fonts.

```bash
python -B skill/scripts/figure.py build --spec skill/examples/apparatus.json --out demo --formats pdf,png
python -B validation/evaluate.py
```

Local validation: 34/34 mechanical and reproducibility checks passed, followed
by actual rendered review. [Scope and findings](validation/SUMMARY.md).
These results are not official scores, hidden-case answers or a baseline-Agent comparison.
The platform independently runs its fixed original cases.

Research, limitations, attribution and licenses are in [the Skill](skill/README.md).
No official inputs, personal credentials or agent conversation traces are published here.
