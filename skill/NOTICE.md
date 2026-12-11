# Attribution

Apparatus Route 1.2.0 is an independently authored integration for challenge-9034312d.
Core source evidence, SVG edit/export and geometry adapters were adapted from the
local Source Diagram project (MIT, copyright 2026 Source Diagram contributors).
The snapshot hashes are retained in the project work records. This package adds
named apparatus ports, interface/medium checking, typed streams, explicit recycle
conditions, step/dependency validation, full claim coverage and portable rebuilds.
Version 1.1 adds newly authored scene.py / scene_api.py and rendered-graphic quality
review. No geometry was copied from the public papers used as visual references.

`scripts/vendor/panel_geometry.py` is unchanged code from
[SakanaAI/AutoIllustrate](https://github.com/SakanaAI/AutoIllustrate), commit
`af1c9a43b8cbcf430089882b8f2b0f05ba25b217`, file `assets/panel_geometry.py`.
SHA-256 `d6ef28fd60e1e28e0769e105598537ba181984cce8b7f15d8be065608b875916`.
It retains Apache-2.0; see `licenses/AutoIllustrate-Apache-2.0.txt`.
The upstream snapshot had no separate NOTICE. No endorsement is implied.

The new integration, instructions and synthetic examples use the MIT terms in
LICENSE.txt, retaining the original copyright. No paper figure, official case,
private data, model weights or benchmark result is redistributed in this Skill.
Other sources are conceptual adaptations, described in references/research.md.
