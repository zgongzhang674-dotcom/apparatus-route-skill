#!/usr/bin/env python3
"""Compose source-linked scientific illustrations from editable SVG primitives.

This complements figure.py: use it when physical shapes, cross-sections or visual
identity across stages explain the science better than a graph of text boxes.
No embedded bitmap, executable SVG, external font or network resource is used.
"""
from __future__ import annotations
import argparse
import copy
import json
import math
from pathlib import Path
import re
import shutil
import sys
import xml.etree.ElementTree as ET
from common import SVG, INK, check_evidence, digest, export_svg, load_json, save_json

TAGS = {"g", "rect", "circle", "ellipse", "path", "line", "polyline", "polygon", "text"}
ATTRS = {"x", "y", "x1", "y1", "x2", "y2", "width", "height", "rx", "ry", "cx", "cy", "r",
         "d", "points", "fill", "stroke", "stroke-width", "stroke-dasharray", "stroke-linecap",
         "stroke-linejoin", "fill-opacity", "stroke-opacity", "text-anchor", "font-weight",
         "font-style", "letter-spacing", "opacity"}
NUMERIC = {"x", "y", "x1", "y1", "x2", "y2", "width", "height", "rx", "ry", "cx", "cy", "r",
           "stroke-width", "fill-opacity", "stroke-opacity", "letter-spacing", "opacity"}
ID = re.compile(r"^[A-Za-z][A-Za-z0-9_.-]*$")
COLOR = re.compile(r"^(#[0-9a-fA-F]{6}|none)$")


def finite(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def node(parent, tag, attrs=None, text=None):
    e = ET.SubElement(parent, f"{{{SVG}}}{tag}", {k: str(v) for k, v in (attrs or {}).items()})
    if text is not None:
        e.text = str(text)
    return e


def inspect(spec, base):
    report, sources, evidence = check_evidence(spec, base)
    errors = report["errors"]
    canvas = spec.get("canvas", {})
    for k in ("width_mm", "height_mm"):
        if not finite(canvas.get(k)) or canvas[k] <= 0:
            errors.append(f"Canvas {k} must be positive")
    if not spec.get("case_id"):
        errors.append("case_id is required")
    claims = {}
    for c in spec.get("claims", []):
        if not c.get("id") or c["id"] in claims:
            errors.append("Missing or duplicate fact/claim ID")
        claims[c.get("id")] = c
        if not c.get("statement") and not all(c.get(k) for k in ("subject", "predicate", "object")):
            errors.append(f"Claim {c.get('id')}: describe the factual statement")
        if not c.get("evidence") or any(e not in evidence for e in c["evidence"]):
            errors.append(f"Claim {c.get('id')}: source evidence required")
    if not claims:
        errors.append("Source facts are required before drawing")
    ids, objects, represented, sizes = set(), [], set(), []

    def walk(o, inherited=None, parent=None):
        oid, tag = o.get("id"), o.get("tag")
        if not isinstance(oid, str) or not ID.fullmatch(oid) or oid in ids or oid.startswith("scene-"):
            errors.append(f"Missing, duplicate or unsafe object ID: {oid!r}")
        ids.add(oid)
        if tag not in TAGS:
            errors.append(f"{oid}: unsupported SVG primitive {tag}")
        ev = o.get("evidence", (inherited or {}).get("evidence", []))
        cf = o.get("claims", (inherited or {}).get("claims", []))
        decorative = o.get("presentation_only", (inherited or {}).get("presentation_only", False))
        if not decorative and (not ev or not cf):
            errors.append(f"{oid}: scientific objects need evidence and source claims")
        if any(e not in evidence for e in ev) or any(c not in claims for c in cf):
            errors.append(f"{oid}: unknown evidence/claim reference")
        represented.update(cf)
        for k, v in o.get("attrs", {}).items():
            if k not in ATTRS:
                errors.append(f"{oid}: unsupported attribute {k}")
            elif k in NUMERIC and not finite(v):
                errors.append(f"{oid}: nonfinite {k}")
            elif k in {"fill", "stroke"} and not COLOR.fullmatch(str(v)):
                errors.append(f"{oid}: use explicit hex colors, not CSS or URLs")
            elif k in {"d", "points"} and not re.fullmatch(r"[MmZzLlHhVvCcSsQqTtAa0-9eE+.,\s-]+", str(v)):
                errors.append(f"{oid}: invalid vector geometry")
        if tag == "text":
            pt = o.get("font_pt", canvas.get("font_pt", 8))
            if not finite(pt) or pt <= 0:
                errors.append(f"{oid}: invalid text size")
            else:
                sizes.append(pt)
            if not str(o.get("text", "")).strip():
                errors.append(f"{oid}: empty visible text")
        arrow = o.get("arrow")
        if arrow and (tag not in {"path", "line", "polyline"} or arrow not in {"end", "both", "start"}):
            errors.append(f"{oid}: unsupported arrow")
        terminal = o.get('terminal')
        if terminal and (tag not in {'path','line','polyline'} or terminal not in {'inhibition','stimulation'} or arrow):
            errors.append(f"{oid}: terminal needs a path and one unambiguous scientific ending")
        if o.get("relation"):
            rel = o["relation"]
            if rel.get("claim") not in cf or rel.get("source") == rel.get("target"):
                errors.append(f"{oid}: relation must identify distinct endpoints and a represented claim")
        meta = {"id": oid, "parent": parent, "evidence": ev, "claims": cf,
                "presentation_only": decorative, "label": o.get("label", o.get("text")),
                "relation": o.get("relation")}
        objects.append(meta)
        for child in o.get("children", []):
            walk(child, meta, oid)
    for item in spec.get("objects", []):
        walk(item)
    omitted = {o.get("id"): o.get("reason") for o in spec.get("omitted_claims", [])}
    for cid in claims:
        if cid not in represented:
            if not omitted.get(cid):
                errors.append(f"Fact {cid} is not represented; document the omission explicitly")
            else:
                report["warnings"].append(f"Omitted {cid}: {omitted[cid]}")
    for o in objects:
        if o["relation"] and any(o["relation"].get(k) not in ids for k in ("source", "target")):
            errors.append(f"{o['id']}: connection refers to missing scene objects")
    minimum = min(sizes, default=0)
    if minimum and minimum < canvas.get("min_font_pt", 7):
        errors.append(f"Smallest text {minimum} pt is below the declared legibility floor")
    report.update(objects=objects, claims=list(claims.values()), minimum_font_pt=minimum,
                  text_count=len(sizes), scientific_review="pending", quality_review="pending",
                  limitations=["Primitive geometry and visual evidence need actual rendered inspection.",
                               "Coverage does not prove correct scientific expression or visual quality.",
                               "Physical dimensions are illustrative unless specifically sourced."])
    return report


def write(spec, target):
    c = spec["canvas"]
    ET.register_namespace("", SVG)
    ET.register_namespace("inkscape", INK)
    root = ET.Element(f"{{{SVG}}}svg", {"width": f"{c['width_mm']}mm", "height": f"{c['height_mm']}mm",
        "viewBox": f"0 0 {c['width_mm']} {c['height_mm']}", "font-family": c.get("font_family", "DejaVu Sans"),
        "fill": "#233340", "stroke-linecap": "round", "stroke-linejoin": "round", "role": "img"})
    node(root, "title", text=spec.get("title", spec["case_id"]))
    node(root, "desc", text=spec.get("description", "Editable scientific illustration; provenance and quality review are separate."))
    defs = node(root, "defs")
    markers = {}
    node(root, "rect", {"id": "scene-background", "width": c["width_mm"], "height": c["height_mm"], "fill": "#FFFFFF"})

    def arrow(color, start=False):
        key = (color, start)
        if key not in markers:
            mid = "scene-arrow-" + str(len(markers))
            markers[key] = mid
            m = node(defs, "marker", {"id": mid, "viewBox": "0 0 4 4", "refX": "0" if start else "4", "refY": "2",
                "markerWidth": "2.1", "markerHeight": "2.1", "markerUnits": "userSpaceOnUse", "orient": "auto"})
            node(m, "path", {"d": "M4,0 L0,2 L4,4 Z" if start else "M0,0 L4,2 L0,4 Z", "fill": color, "stroke": "none"})
        return f"url(#{markers[key]})"

    def draw(o, parent, inherited=None):
        attrs = dict(o.get("attrs", {}), id=o["id"])
        meta = {k: o.get(k, (inherited or {}).get(k, [])) for k in ("evidence", "claims")}
        for k in meta:
            if meta[k]:
                attrs["data-" + k] = " ".join(meta[k])
        if o.get("relation"):
            attrs.update({"data-" + k: v for k, v in o["relation"].items()})
        if o["tag"] == "g" and parent is root:
            attrs[f"{{{INK}}}groupmode"] = "layer"
            attrs[f"{{{INK}}}label"] = o.get("label", o["id"])
        if o.get("arrow"):
            color = attrs.get("stroke", "#233340")
            if o["arrow"] in {"end", "both"}:
                attrs["marker-end"] = arrow(color)
            if o["arrow"] in {"start", "both"}:
                attrs["marker-start"] = arrow(color, True)
        if o.get('terminal'):
            color=attrs.get('stroke','#233340');kind=o['terminal'];key=(color,kind)
            if key not in markers:
                mid='scene-semantic-'+str(len(markers));markers[key]=mid
                m=node(defs,'marker',{'id':mid,'viewBox':'0 0 4 4','refX':'4','refY':'2',
                    'markerWidth':'2.5','markerHeight':'2.5','markerUnits':'userSpaceOnUse','orient':'auto','overflow':'visible'})
                node(m,'path',{'d':'M4,0 V4' if kind=='inhibition' else 'M0,0 L4,2 L0,4 Z',
                    'stroke':color,'stroke-width':'.65','fill':'none' if kind=='inhibition' else '#FFFFFF'})
            attrs['marker-end']=f'url(#{markers[key]})'
        if o["tag"] == "text":
            # viewBox units are mm: convert physical point size to mm.
            attrs["font-size"] = o.get("font_pt", c.get("font_pt", 8)) * 25.4 / 72
            attrs["stroke"] = "none"
        e = node(parent, o["tag"], attrs, o.get("text") if o["tag"] == "text" else None)
        for child in o.get("children", []):
            draw(child, e, meta)
    for obj in spec["objects"]:
        draw(obj, root)
    ET.ElementTree(root).write(target, encoding="utf-8", xml_declaration=True)


def build(spec_path, out, formats=("pdf", "png")):
    spec_path, out = Path(spec_path).resolve(), Path(out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    spec = load_json(spec_path)
    report = inspect(spec, spec_path.parent)
    report["status"] = "failed" if report["errors"] else "mechanical_checks_passed"
    save_json(out / "validation.json", report)
    if report["errors"]:
        raise ValueError("; ".join(report["errors"]))
    write(spec, out / "figure.svg")
    editable = copy.deepcopy(spec)
    for i, source in enumerate(editable["sources"]):
        origin = (spec_path.parent / source["path"]).resolve()
        rel = Path("sources") / f"{i+1}-{origin.name}"
        dest = out / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        if origin != dest.resolve():
            shutil.copyfile(origin, dest)
        source.update(path=rel.as_posix(), sha256=digest(dest))
    save_json(out / "figure.source.json", editable)
    (out / "reproduce").mkdir(exist_ok=True)
    for name in ("scene.py", "common.py"):
        origin, dest = Path(__file__).parent / name, out / "reproduce" / name
        if origin.resolve() != dest.resolve():
            shutil.copyfile(origin, dest)
    (out / "REPRODUCE.txt").write_text("From this directory:\npython -B reproduce/scene.py --spec figure.source.json --out rebuilt\nRepeat scientific and visual review after edits.\n", encoding="utf-8")
    save_json(out / "provenance.json", {"case_id": spec["case_id"], "objects": report["objects"],
        "sources": report["sources"], "evidence": report["evidence"], "claims": report["claims"],
        "scientific_review": "pending", "quality_review": "pending", "input_spec_sha256": digest(spec_path)})
    result = export_svg(out / "figure.svg", out, spec["canvas"].get("dpi", 300), formats)
    save_json(out / "export-checks.json", result)
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--spec", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--formats", default="pdf,png")
    args = p.parse_args()
    try:
        formats = tuple(args.formats.split(","))
        if not formats or any(f not in {"pdf", "png", "tiff", "eps"} for f in formats):
            raise ValueError("Supported exports: pdf,png,tiff,eps")
        r = build(args.spec, args.out, formats)
        print(json.dumps({"status": r["status"], "source": str(Path(args.out) / "figure.source.json"),
                          "scientific_review": "pending", "quality_review": "pending"}))
        return 0 if r["status"] == "ok" else 3
    except Exception as e:
        save_json(Path(args.out) / "failure.json", {"status": "failed", "error": str(e)})
        print(json.dumps({"status": "failed", "error": str(e)}))
        return 2


if __name__ == "__main__":
    sys.exit(main())
