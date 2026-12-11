# Local validation — 2026-12-11

34/34 synthetic checks passed. Run `python -B validation/evaluate.py` to repeat them.
The runner creates its own synthetic raw fixtures and saves detailed machine results
and actual SVG/PDF/PNG outputs under validation/. It does not test official cases.

- Six-module apparatus: six source-bound directions and twelve named ports.
- Parallel workflow: branch numbering, stage containment and correct convergence.
- Typed biological relations: activation, inhibition and undirected association.
- Actual CSV mapping: original strings, units, bar-height ratios and line order.
- Source-preserving edit: original SHA-256 retained, no unexpected subtree change,
  rendered pixel difference confined to the requested label; raised text retained.
- Three generated output bundles rebuilt outside the project with identical PNG pixels.
- Fault injection detects wrong endpoints/ports/media, missing facts and source versions,
  ordering/cycles, geometry failures, stale edits, NaN, unit drift and incomplete contracts.
- Missing fonts are explicit partial results; absent exporters cannot reuse stale files.

Actual visual review covered apparatus, parallel route, relationship glyphs, charts,
and pre/post-edit previews. It found an inhibition bar merging with the target border;
the renderer now separates it by 1.5 mm while preserving the semantic target anchor.
The revised render was inspected and checks repeated. The Chinese apparatus PDF is
180 by 125 mm with an embedded font; PNG is 2126 by 1476 px at 300 DPI.

Automated results do not replace scientific or visual review. No independent LLM
baseline comparison, official-case score, experimental feasibility or CMYK/ICC
compliance is claimed. Comparisons with prior work are qualitative except for actual
reuse of the AutoIllustrate geometry code. See the linked research record.
