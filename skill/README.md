# Apparatus Route

Agent Skill for source-grounded experimental apparatus and research workflows.
Version 1.2.0 · Challenge `challenge-9034312d` · Python 3.10+.

Start with [SKILL.md](SKILL.md). It guides the Agent to read actual materials,
check source facts, build/edit real vectors and inspect rendered outputs.
No external model API or GPU is required by the helper scripts.

Version 1.1 adds source-linked native vector composition for physical sections,
curved tubing and object identities across workflow stages. It requires comparison
with actual scientific graphics across seven communication-quality dimensions;
mechanical checks alone do not establish visual quality. See
[illustration](references/illustration.md) and [quality review](references/quality.md).

Version 1.2 adds [anchored mechanisms](references/mechanisms.md), visible inhibitory
terminals, shared semantic legends and explicit crossing diagnostics. Read-only
XLSX extraction preserves cells, formulas and cached values through editable
scatter/line/bar plots. Protected-region render comparisons catch visual changes
caused by ancestor transforms even when descendant XML remains unchanged.
Actual-size and grayscale previews accompany PDF text bounds. These capabilities
remain source-driven; neither examples nor reference papers are formal answers.

The distinctive contract keeps source claims, named ports, typed streams,
step dependencies, geometry and actual exports separately checkable.
Material, energy, signal, waste and recycle lines share style definitions with
their legend. Source-preserving edits operate on the actual SVG objects.
Direct CSV plots retain row/column/value mappings. Generated diagram bundles
include local sources and scripts for relocatable reproduction.

Install optional render dependencies with `python -m pip install -r requirements.txt`;
Linux also needs Cairo, Poppler/fontconfig for complete checks, and a CJK font
for the Chinese demonstration. [Runtime details](references/runtime.md).

```bash
python -B scripts/inspect_source.py --probe
python -B scripts/figure.py build --spec examples/apparatus.json --out demo --formats pdf,png
python -B scripts/audit.py --package .
```

Run generated artifacts outside the Skill directory for package validation.
The [minimal example](examples/README.md) is synthetic. It is not an official
case or an experimentally valid design. Read [graph specification](references/graph-spec.md),
[editing](references/editing.md), and [chart mapping](references/charts.md) only as needed.

Limitations: the Agent must interpret scientific evidence; validators do not
prove entailment or physical feasibility. The module renderer uses simple shapes
and explicit routing; advanced source-native drawings need their native tools.
Rendering, fonts and color compliance require real runtime inspection. No formal
benchmark scores or baseline-Agent gains are claimed by this repository.

Maintenance: retain format version and source hashes; keep failure cases in local
validation, recheck the example and isolated edits after changing scripts; record
remaining uncertainty rather than weakening checks. [Research](references/research.md),
[code attribution](NOTICE.md), [license](LICENSE.txt).
