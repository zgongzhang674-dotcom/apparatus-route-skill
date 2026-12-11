"""Small authoring helpers for scene.py; units are mm, text sizes are physical pt.

Use ordinary Python loops to repeat source-supported shapes without duplicating
large JSON blocks. These are drawing primitives, not a library of scientific facts.
"""
INK = "#233340"


def primitive(tag, ident, **attrs):
    return {"id": ident, "tag": tag, "attrs": attrs}


def rect(ident, x, y, w, h, fill="#FFFFFF", stroke=INK, sw=.35, rx=0):
    return primitive("rect", ident, x=x, y=y, width=w, height=h, fill=fill,
                     stroke=stroke, rx=rx, **{"stroke-width": sw})


def circle(ident, x, y, r, fill="#FFFFFF", stroke=INK, sw=.35):
    return primitive("circle", ident, cx=x, cy=y, r=r, fill=fill,
                     stroke=stroke, **{"stroke-width": sw})


def path(ident, d, color=INK, sw=.35, fill="none", arrow=None, dash=None):
    item = primitive("path", ident, d=d, stroke=color, fill=fill, **{"stroke-width": sw})
    if arrow:
        item["arrow"] = arrow
    if dash:
        item["attrs"]["stroke-dasharray"] = dash
    return item


def text(ident, x, y, content, pt=8, color=INK, bold=False, anchor="start"):
    return dict(primitive("text", ident, x=x, y=y, fill=color,
                **{"text-anchor": anchor, "font-weight": "bold" if bold else "normal"}),
                text=content, font_pt=pt)


def group(ident, children, claims=None, evidence=None, label=None, presentation_only=False):
    item = {"id": ident, "tag": "g", "children": children, "label": label or ident}
    if claims is not None:
        item["claims"] = claims
    if evidence is not None:
        item["evidence"] = evidence
    if presentation_only:
        item["presentation_only"] = True
    return item


def relation(item, claim, source, target):
    """Name real scene endpoints; this does not infer or verify physical routing."""
    item["relation"] = {"claim": claim, "source": source, "target": target}
    return item
