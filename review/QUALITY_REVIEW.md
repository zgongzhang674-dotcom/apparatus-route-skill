# Actual figure comparisons and limits — version 1.2.0

These are locally authored development examples and deterministic helper comparisons,
not official challenge cases, independent Agent trials, a human reader study or measured
Agent uplift. We inspected actual paper figures, captions, relevant text and original data.

## Scientific sources and scope

- Jaruszewicz-Błońska, Kosiuk, Prus & Lipniacki (2023), [PLOS ONE 18:e0286416](https://doi.org/10.1371/journal.pone.0286416),
  Fig.1A/B, PDF p.4 and model equations p.5–7. Our 13-node/18-link drawing is a two-feedback
  overview. The original reduced kinetic diagram includes basal production/loss and rate
  constants that are outside the overview. It is more complete and compact; our drawing
  must not replace a task asking for the complete kinetic model.
- Kamat, Robbings et al. (2021), [eLife 10:e66716](https://doi.org/10.7554/eLife.66716),
  Fig.8A–D, PDF p.19–20 and the actual Figure 8 source workbook. Four source panels contain
  421, 7, 801 and 413 observations, totaling 1,642 points / 3,284 cell bindings. The scatter
  panel retains observations without fitting the published curve. Condition sequences
  are sourced, but precise switching times are not reconstructed. The original condition
  bands are more informative about timing.
- The preservation example edits this project's existing v1.1 SVG based on Bell & Molloy
  (2020), [PLOS ONE 15:e0244103](https://doi.org/10.1371/journal.pone.0244103), Fig.1J–K.
  It is not the authors' original editable source. Only its title changes.

Original paper crops are CC BY, with attribution on the comparison sheets. Derived
vectors and source-reading notes are separate from the original figures. The source
manifest records original URLs and hashes; the original papers retain authority.

## Two rounds of improvement

The first round added named-port mechanism connections, typed regulatory terminals,
read-only workbook extraction with cell/formula/cache lineage, dense data paths and
pixel-protected SVG edits. We then compared actual generated drafts to the papers.
Two path overlaps falsely suggested junctions; inhibition caps were obscured by node
borders; a compartment label crossed a route; dense point markers obscured variation;
condition information was missing. The second round fixed these in reusable code or
guidance, revised the layouts and inspected the real exports again. The mechanism was
reduced from 180×180 to 180×148 mm without reducing node sizes or font sizes. One true
line crossing remains and has a localized visible gap, explicitly meaning no junction.

## Seven-dimensional visual review

|Dimension|Observed final output|Remaining limit|
|---|---|---|
|Scientific objects|Distinct protein/transcript/complex/process states and nuclear compartment; real chart values and units|Overview omits basal turnover; symbols are conventions, not a full SBGN implementation|
|Narrative|TNF–IKK–nuclear NF-κB path and two feedback routes; actual experimental condition sequences|Chart timing bands and the published fit are not recreated|
|Space and connections|Named endpoints, visible inhibitory caps, overlap removal, explicit no-junction crossing|Bend placement is still authored; automatic endpoints are not automatic correct layout|
|Layout|180×148 mm mechanism, consistent 90×77 mm chart panels|The original kinetic figure remains more information-dense|
|Typography|PDF text embedded, smallest final labels 7 pt, no text outside page|No physically calibrated display or printed proof; double-column artwork needs relayout at single-column width|
|Color and legend|Meaning also carried by terminal shapes, dashes and marks; actual grayscale previews checked|No color-vision participant study|
|Target-size readability|Actual 96 DPI previews plus enlarged views inspected; units, route termini and no-junction gap readable|Agent judgment, not blinded reader testing|

## Reproducible observations

The same 421-point Figure 8A input and 180×112 mm canvas were passed to frozen v1/v2
and v3 helpers; v1/v2 plotting code was identical. The v3 axis range choice is explicit,
does not clip data, and all points remain. This is a deterministic helper comparison,
not an independent baseline-Agent experiment. No quality score or gain percentage is invented.

The title-only edit preserved the original SVG bytes and 69 unchanged subtrees; the
designated apparatus region changed by zero pixels. A separate ancestor-transform fault
was accepted by v2 but rejected by v3 after 59,846 protected pixels changed. This is an
observed reliability improvement. Seven cached workbook formulas were independently
checked against their source cells; cached values are not claimed to have been recalculated.
Missing cache, wrong headers, altered lineage and clipping ranges were rejected.

The new 14 checks and existing 34 regression checks passed. Those counts are not visual
quality scores. Mechanism, chart and edited SVG exports were reproduced in relocated
directories with identical PNG pixels. Individual local helpers took roughly 1–5 seconds;
this excludes Agent reading, scientific judgment and initial layout, and does not prove
end-to-end performance under a platform time budget. Formal input cases were unavailable.

Run the public reproduction command from the repository README to regenerate all six
examples with real SVG/PDF/PNG files, source copies and mappings. Read each original paper
and inspect the comparison images before interpreting these scoped results.
