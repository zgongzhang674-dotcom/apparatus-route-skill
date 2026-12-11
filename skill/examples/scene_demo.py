#!/usr/bin/env python3
"""Minimal vector-composition example; scientific content is explicitly synthetic."""
import argparse
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from scene_api import group, rect, path, text, relation
from common import digest, save_json
from scene import build

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--out", required=True)
args = p.parse_args()
out = Path(args.out).resolve()
out.mkdir(parents=True, exist_ok=True)
source = Path(__file__).with_name("scene-source.txt").resolve()
spec = {
    "case_id": "synthetic-scene-demo", "title": "Manual transfer (synthetic)",
    "canvas": {"width_mm": 150, "height_mm": 75, "font_pt": 8, "font_family": "DejaVu Sans", "dpi": 300},
    "sources": [{"id": "s", "path": str(source), "sha256": digest(source), "version": "synthetic v1"}],
    "evidence": [{"id": "e", "source": "s", "locator": {"kind": "lines", "start": 2, "end": 3},
                  "excerpt": "Liquid is manually transferred from a source vessel into a collection vessel."}],
    "claims": [{"id": "transfer", "statement": "A manual transfer connects two vessel states, not a pipe.", "evidence": ["e"]}],
    "objects": [
        group("heading", [text("title", 7, 9, "Manual transfer · synthetic example", 10, bold=True)], presentation_only=True),
        group("source-vessel", [rect("source-liquid", 21, 35, 28, 20, "#D7EDF7", "none"),
            path("source-wall", "M20,27 L20,56 L50,56 L50,27", "#596773", .5),
            path("source-level", "M21,35 L49,35", "#0072B2", .4),
            text("source-label", 35, 64, "Source vessel", anchor="middle")], ["transfer"], ["e"]),
        group("collection-vessel", [rect("collected-liquid", 101, 45, 28, 10, "#D7EDF7", "none"),
            path("collection-wall", "M100,27 L100,56 L130,56 L130,27", "#596773", .5),
            path("collection-level", "M101,45 L129,45", "#0072B2", .4),
            text("collection-label", 115, 64, "Collection vessel", anchor="middle")], ["transfer"], ["e"]),
        group("action", [relation(path("action-arrow", "M57,40 L93,40", arrow="end"), "transfer", "source-vessel", "collection-vessel"),
            text("action-label", 75, 34, "Manual transfer", anchor="middle")], ["transfer"], ["e"]),
        group("scope", [text("scope-note", 7, 72, "Process states, not physical plumbing. Shapes and fill levels are illustrative.", 7)], ["transfer"], ["e"])
    ]
}
save_json(out / "draft.json", spec)
result = build(out / "draft.json", out)
print(result["status"])
