# Apparatus Route 1.1.0

[Agent Skill](skill/SKILL.md) · [Illustration API](skill/references/illustration.md) · [Quality protocol](skill/references/quality.md)

This branch preserves the quality revision separately from the submitted v1.0.0
on `main`. No competition submission is created by publishing this branch.

The skill builds or revises source-grounded, editable scientific apparatus and
workflow diagrams. Version 1.1 adds physical vector composition, identity tracking
across workflow stages, word-aware label wrapping, and separate communication-quality
review. Renderers require no model API or GPU.

## Actual graphic comparisons

The comparisons show a published paper figure, a v1 module rendering and a new
vector rendering of selected high-level facts. They are qualitative, locally authored
examples, not independent Agent trials or official challenge results. Original papers
retain more experimental detail. Cleaner graphics alone do not prove superiority.

![Apparatus comparison](review/bell-comparison.png)

![Workflow comparison](review/povlsen-comparison.png)

[Detailed review](review/QUALITY_REVIEW.md) · [Comparison PDF](review/paper-comparisons.pdf)

References: Bell & Molloy (2020), PLOS ONE, Fig.1J–K,
[doi:10.1371/journal.pone.0244103](https://doi.org/10.1371/journal.pone.0244103);
Povlsen, Bentzen et al. (2023), eLife 12:e81810, Fig.1A,
[doi:10.7554/eLife.81810](https://doi.org/10.7554/eLife.81810).
The original reference crops are CC BY and credited on the comparison sheets.
New drawings are simplified original vectors, not complete reproductions or real measurements.

## Local evidence and limits

The existing 34 mechanical/regression checks pass, and 14 new checks cover scene
exports, source/claim errors, physical text sizes, portability, the runnable example
and the quality-review record. These counts are not visual-quality scores.
Actual colored and grayscale 180 mm renders were inspected. A 90 mm single-column
version requires relayout. No independent reader study or official-case gain is claimed.

Run `python -B skill/examples/scene_demo.py --out /tmp/scene-demo` for the minimal
synthetic illustration example, or follow the module example in skill/README.md.
The skill directory contains only the runtime text resources, with no paper figures,
prepared official answers, private sources, conversation traces or credentials.
