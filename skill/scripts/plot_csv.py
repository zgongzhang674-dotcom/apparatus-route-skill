#!/usr/bin/env python3
"""Direct, editable bar/line plots from actual CSV columns; no fitting/statistics."""
import argparse
import json
import math
from pathlib import Path
import re
import shutil
import sys
import xml.etree.ElementTree as ET
from common import SVG, INK, digest, load_json, save_json, read_table, export_svg
from figure import element, text_element, text_width


def build(spec_path, out):
    spec_path, out = Path(spec_path).resolve(), Path(out)
    spec = load_json(spec_path)
    source = (spec_path.parent / spec["source"]["path"]).resolve()
    sha = digest(source)
    if spec["source"].get("sha256") and spec["source"]["sha256"] != sha:
        raise ValueError("Source hash mismatch")
    columns, rows = read_table(source, spec.get("delimiter"))
    if not rows or not spec.get("case_id"):
        raise ValueError("Nonempty actual source data and case_id required")
    kind, series, xcol = spec["kind"], spec["series"], spec["x_column"]
    if kind not in {"bar", "line"} or xcol not in columns or not series:
        raise ValueError("Use bar/line with existing x_column and nonempty series")
    if any(s["column"] not in columns or not s.get("label") or not re.fullmatch(r"#[0-9a-fA-F]{6}", s.get("color", "")) for s in series):
        raise ValueError("Every series needs an existing column, a legend label and a #RRGGBB color")
    if len({s.get("unit", "") for s in series}) > 1:
        raise ValueError("Different units require separate panels, not a shared axis")
    for s in series:
        if s.get("unit_column"):
            if s["unit_column"] not in columns:
                raise ValueError("Unit column is missing")
            units = {r[s["unit_column"]] for r in rows}
            if units != {s.get("unit", "")}:
                raise ValueError("Displayed unit differs from the actual source unit column")
    def number(value):
        result = float(value)
        if not math.isfinite(result):
            raise ValueError("Missing/nonfinite source values cannot be replaced with invented data")
        return result
    xs = [number(r[xcol]) for r in rows] if kind == "line" else list(range(len(rows)))
    if kind == "line" and any(a >= b for a, b in zip(xs, xs[1:])):
        raise ValueError("Line x values must be strictly increasing; inspect duplicates/order, do not silently sort or aggregate")
    ys = [[number(row[s["column"]]) for row in rows] for s in series]
    all_y = [y for values in ys for y in values]
    low, high = min(0, min(all_y)), max(0, max(all_y))
    if low == high:
        high = low + 1
    span = high-low
    high += span * .1
    if low < 0:
        low -= span * .1
    rough = (high-low)/5
    magnitude = 10**math.floor(math.log10(rough))
    tick_step = next(v*magnitude for v in (1,2,2.5,5,10) if v*magnitude >= rough)
    low,high = math.floor(low/tick_step)*tick_step, math.ceil(high/tick_step)*tick_step
    width, height, dpi = spec.get("width_mm", 180), spec.get("height_mm", 112), spec.get("dpi", 300)
    if not all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and v > 0 for v in (width, height, dpi)):
        raise ValueError("Canvas and DPI must be positive finite values")
    if width < 100 or height < 70:
        raise ValueError("This plot template needs at least 100 by 70 mm; adapt a native plot for smaller targets")
    left, right, top, bottom = 26, width-10, 24, height-25
    X = lambda i: left+(i+.5)*(right-left)/len(rows) if kind == "bar" else left+(xs[i]-min(xs))*(right-left)/(max(xs)-min(xs) or 1)
    Y = lambda y: bottom-(y-low)*(bottom-top)/(high-low)
    font = spec.get("font_family", "DejaVu Sans")
    root = ET.Element(f"{{{SVG}}}svg", {"width":f"{width}mm", "height":f"{height}mm", "viewBox":f"0 0 {width} {height}", "font-family":font})
    element(root, "title", text=spec.get("title", spec["case_id"]))
    element(root, "metadata", text=json.dumps({"case_id":spec["case_id"], "source_sha256":sha, "mapping":"direct source values; no inference"}))
    element(root, "rect", {"width":width, "height":height, "fill":"white"})
    def layer(ident):
        return element(root,"g",{"id":ident,f"{{{INK}}}groupmode":"layer",f"{{{INK}}}label":ident})
    axes, marks, labels, legend = [layer(n) for n in ("axes","data-marks","labels","legend")]
    title = spec.get("title", "")
    if text_width(title, 10) > width-12:
        raise ValueError("Title overflows; shorten or enlarge")
    text_element(labels,"title",6,6,title,10)
    for i in range(round((high-low)/tick_step)+1):
        value = low+tick_step*i
        y = Y(value)
        element(axes,"path",{"id":f"grid-{i}","d":f"M{left},{y} H{right}","stroke":"#D8E0E5","stroke-width":.2})
        text_element(labels,f"ytick-{i}",left-2,y+1,f"{value:.3g}",7,"end")
    element(axes,"path",{"id":"axis-lines","d":f"M{left},{top} V{bottom} H{right}","fill":"none","stroke":"#304657","stroke-width":.4})
    if low < 0:
        element(axes,"path",{"id":"zero-baseline","d":f"M{left},{Y(0)} H{right}","stroke":"#304657","stroke-width":.3})
    mappings = []
    for si, (s, values) in enumerate(zip(series, ys)):
        points = []
        for ri, (r, value) in enumerate(zip(rows, values)):
            x, y = X(ri), Y(value)
            ident = f"series-{si+1}-row-{ri+1}"
            attrs = {"id":ident,"fill":s["color"],"data-row":ri+1,"data-column":s["column"],"data-value":r[s["column"]]}
            if kind == "bar":
                barw=(right-left)/len(rows)*.7/len(series)
                element(marks,"rect",dict(attrs,x=x-.35*(right-left)/len(rows)+si*barw,y=min(y,Y(0)),width=barw*.9,height=abs(y-Y(0))))
            else:
                element(marks,"circle",dict(attrs,cx=x,cy=y,r=.9))
                points.append([x,y])
            mappings.append({"element":ident,"row":ri+1,"x_column":xcol,"raw_x":r[xcol],"y_column":s["column"],"raw_y":r[s["column"]],"unit":s.get("unit",""),"source_sha256":sha})
        if kind == "line":
            element(marks,"path",{"id":f"series-{si+1}-line","d":"M"+" L".join(f"{x},{y}" for x,y in points),"fill":"none","stroke":s["color"],"stroke-width":.5})
    max_tick_width = (right-left)/max(1,len(rows))*.9
    if kind == "line":
        tick_rows = sorted(set(round(i*(len(rows)-1)/min(5,len(rows)-1)) for i in range(min(5,len(rows)-1)+1))) if len(rows)>1 else [0]
    else:
        tick_rows = list(range(len(rows)))
    for ri in tick_rows:
        label=rows[ri][xcol]
        if kind == "bar" and text_width(label,7)>max_tick_width:
            raise ValueError("Category labels overlap; use a larger canvas, shorter verified labels, or a native horizontal plot")
        text_element(labels,f"xtick-{ri+1}",X(ri),bottom+4,label,7,"middle")
    text_element(labels,"x-label",(left+right)/2,height-12,spec.get("x_label",xcol),8,"middle")
    ylabel=text_element(labels,"y-label",6,(top+bottom)/2,spec.get("y_label",series[0].get("unit","")),8,"middle")
    ylabel.set("transform",f"rotate(-90 6 {(top+bottom)/2})")
    lx=left
    for si,s in enumerate(series):
        needed=8+text_width(s["label"],8)
        if lx+needed>right:
            raise ValueError("Legend too wide; split panels or use a larger canvas")
        element(legend,"rect",{"id":f"legend-swatch-{si+1}","x":lx,"y":14,"width":4,"height":3,"fill":s["color"]})
        text_element(legend,f"legend-label-{si+1}",lx+6,17,s["label"],8)
        lx+=needed+6
    out.mkdir(parents=True, exist_ok=True)
    target=out/"figure.svg"
    ET.ElementTree(root).write(target,encoding="utf-8",xml_declaration=True)
    save_json(out/"data-mapping.json",{"case_id":spec["case_id"],"source_sha256":sha,"marks":mappings,"scientific_review":"pending"})
    (out/"sources").mkdir(exist_ok=True)
    dest=out/"sources"/source.name
    if source != dest.resolve():
        shutil.copyfile(source,dest)
    spec["source"].update(path="sources/"+source.name,sha256=sha)
    save_json(out/"plot.source.json",spec)
    runtime=out/"reproduce"
    (runtime/"vendor").mkdir(parents=True,exist_ok=True)
    for name in ("plot_csv.py","figure.py","common.py","process_graph.py","vendor/panel_geometry.py"):
        origin,destination=Path(__file__).parent/name,runtime/name
        if origin.resolve()!=destination.resolve():
            shutil.copyfile(origin,destination)
    (out/"REPRODUCE.txt").write_text("python -B reproduce/plot_csv.py --spec plot.source.json --out rebuilt\n",encoding="utf-8")
    exports=export_svg(target,out,dpi,("pdf","png"))
    save_json(out/"export-checks.json",exports)
    return exports["status"]


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--spec",required=True)
    p.add_argument("--out",required=True)
    args=p.parse_args()
    try:
        status=build(args.spec,args.out)
        print(json.dumps({"status":status,"source_review":"pending","visual_review":"pending"}))
        sys.exit(0 if status=="ok" else 3)
    except Exception as e:
        save_json(Path(args.out)/"failure.json",{"status":"failed","error":str(e)})
        print(json.dumps({"status":"failed","error":str(e)}))
        sys.exit(2)
