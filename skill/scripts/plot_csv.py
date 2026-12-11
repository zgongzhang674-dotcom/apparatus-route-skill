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
    upstream={};upstream_path=None;book_path=None;book_sha=None
    if spec['source'].get('upstream_mapping'):
        upstream_path=(spec_path.parent/spec['source']['upstream_mapping']).resolve()
        record=load_json(upstream_path)
        book_path=(spec_path.parent/spec['source']['upstream_source']).resolve()
        book_sha=digest(book_path)
        if record['csv_sha256']!=sha or record['source_sha256']!=book_sha:raise ValueError('Upstream cell map/source does not match this data version')
        upstream={(c['csv_row'],c['csv_column']):c for c in record['cells']}
    columns, rows = read_table(source, spec.get("delimiter"))
    if not rows or not spec.get("case_id"):
        raise ValueError("Nonempty actual source data and case_id required")
    kind, series, xcol = spec["kind"], spec["series"], spec["x_column"]
    if kind not in {"bar", "line", "scatter"} or xcol not in columns or not series:
        raise ValueError("Use bar/line/scatter with existing x_column and nonempty series")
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
    xs = [number(r[xcol]) for r in rows] if kind in {"line","scatter"} else list(range(len(rows)))
    xmin,xmax=min(xs),max(xs)
    if spec.get('x_limits') is not None:
        if not spec.get('axis_range_reason') or len(spec['x_limits'])!=2:raise ValueError('Explicit x_limits require a reason')
        xmin,xmax=map(number,spec['x_limits'])
        if xmin>=xmax or min(xs)<xmin or max(xs)>xmax:raise ValueError('x limits clip actual source values')
    if xmin==xmax:xmin,xmax=xmin-.5,xmax+.5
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
    if spec.get('y_limits') is not None:
        if not spec.get('axis_range_reason') or len(spec['y_limits'])!=2:
            raise ValueError('Explicit y_limits require an axis_range_reason')
        low,high=map(number,spec['y_limits'])
        if low>=high or min(all_y)<low or max(all_y)>high or (kind=='bar' and not low<=0<=high):
            raise ValueError('Axis range clips actual values or hides the bar zero baseline')
        rough=(high-low)/5;magnitude=10**math.floor(math.log10(rough))
        tick_step=next(v*magnitude for v in (1,2,2.5,5,10) if v*magnitude>=rough)
    width, height, dpi = spec.get("width_mm", 180), spec.get("height_mm", 112), spec.get("dpi", 300)
    if not all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and v > 0 for v in (width, height, dpi)):
        raise ValueError("Canvas and DPI must be positive finite values")
    if width < 80 or height < 65:
        raise ValueError("This plot template needs at least 80 by 65 mm; adapt a native plot for smaller targets")
    compact=width<120
    left, right, top, bottom = (20 if compact else 26), width-8, (18 if spec.get('legend',True) is False else 24), height-19
    X = lambda i: left+(i+.5)*(right-left)/len(rows) if kind == "bar" else left+(xs[i]-xmin)*(right-left)/(xmax-xmin)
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
    for i,line in enumerate(spec.get('condition_notes',[])):
        if text_width(line,7)>width-12:raise ValueError('Condition note too long; split into lines or widen')
        if spec.get('legend',True):raise ValueError('Use condition notes with legend=false or arrange a custom panel')
        text_element(labels,f'condition-note-{i}',6,11+i*3,line,7)
    if len(spec.get('condition_notes',[]))>2:raise ValueError('At most two condition notes fit this compact panel')
    ticks=[low+tick_step*i for i in range(math.floor((high-low)/tick_step+1e-8)+1)]
    for i,value in enumerate(ticks):
        y = Y(value)
        element(axes,"path",{"id":f"grid-{i}","d":f"M{left},{y} H{right}","stroke":"#D8E0E5","stroke-width":.2})
        text_element(labels,f"ytick-{i}",left-2,y+1,f"{value:.3g}",7,"end")
    element(axes,"path",{"id":"axis-lines","d":f"M{left},{top} V{bottom} H{right}","fill":"none","stroke":"#304657","stroke-width":.4})
    if low < 0:
        element(axes,"path",{"id":"zero-baseline","d":f"M{left},{Y(0)} H{right}","stroke":"#304657","stroke-width":.3})
    mappings = []
    for si, (s, values) in enumerate(zip(series, ys)):
        marker=s.get('marker',('circle','square','triangle')[si%3])
        if marker not in {'circle','square','triangle','none'}:raise ValueError('Unsupported point marker')
        if kind=='scatter' and marker=='none':raise ValueError('Scatter needs visible marks')
        dash=s.get('dash',('', '1.8 1', '.6 .8')[si%3])
        if not re.fullmatch(r'[0-9. ,]*',dash):raise ValueError('Invalid dash pattern')
        radius=s.get('marker_radius_mm',.6 if compact else .9)
        if not isinstance(radius,(int,float)) or not .1<=radius<=2:raise ValueError('Marker radius must be 0.1 to 2 mm')
        points = []
        for ri, (r, value) in enumerate(zip(rows, values)):
            x, y = X(ri), Y(value)
            ident = f"series-{si+1}-row-{ri+1}"
            attrs = {"id":ident,"fill":s["color"],"data-row":ri+1,"data-column":s["column"],"data-value":r[s["column"]]}
            if kind == "bar":
                barw=(right-left)/len(rows)*.7/len(series)
                element(marks,"rect",dict(attrs,x=x-.35*(right-left)/len(rows)+si*barw,y=min(y,Y(0)),width=barw*.9,height=abs(y-Y(0))))
            else:
                if marker=='circle':element(marks,"circle",dict(attrs,cx=x,cy=y,r=radius))
                elif marker=='square':element(marks,"rect",dict(attrs,x=x-radius,y=y-radius,width=2*radius,height=2*radius))
                elif marker=='triangle':element(marks,"polygon",dict(attrs,points=f'{x},{y-radius} {x-radius},{y+radius} {x+radius},{y+radius}'))
                points.append([x,y])
            mapping={"element":ident if marker!='none' or kind=='bar' else f'series-{si+1}-line',"vertex_index":ri if marker=='none' else None,"row":ri+1,"x_column":xcol,"raw_x":r[xcol],"y_column":s["column"],"raw_y":r[s["column"]],"unit":s.get("unit",""),"source_sha256":sha}
            if upstream:
                for axis,col in [('x',xcol),('y',s['column'])]:
                    cell=upstream.get((ri+1,col))
                    if not cell or cell['csv_value']!=r[col]:raise ValueError('Cell lineage differs from actual CSV')
                    mapping['upstream_'+axis]={k:cell[k] for k in ('sheet','cell','source_type','source_value','cached_value','unit')}
                mapping['workbook_sha256']=book_sha
            mappings.append(mapping)
        if kind == "line":
            element(marks,"path",{"id":f"series-{si+1}-line","d":"M"+" L".join(f"{x},{y}" for x,y in points),"fill":"none","stroke":s["color"],"stroke-width":.35,"stroke-dasharray":dash})
    max_tick_width = (right-left)/max(1,len(rows))*.9
    if kind in {"line","scatter"}:
        rough=(xmax-xmin)/5;mag=10**math.floor(math.log10(rough))
        step=next(v*mag for v in (1,2,2.5,5,10) if v*mag>=rough)
        ticks=spec.get('x_ticks',[i*step for i in range(math.ceil(xmin/step),math.floor(xmax/step)+1)])
        if not ticks or any(not isinstance(v,(int,float)) or not math.isfinite(v) or not xmin<=v<=xmax for v in ticks):raise ValueError('Invalid x ticks')
        for i,val in enumerate(ticks):
            text_element(labels,f'xtick-{i+1}',left+(right-left)*(val-xmin)/(xmax-xmin),bottom+4,f'{val:.4g}',7,'middle')
        tick_rows=[]
    else:
        tick_rows = list(range(len(rows)))
    for ri in tick_rows:
        label=rows[ri][xcol]
        if kind == "bar" and text_width(label,7)>max_tick_width:
            raise ValueError("Category labels overlap; use a larger canvas, shorter verified labels, or a native horizontal plot")
        text_element(labels,f"xtick-{ri+1}",X(ri),bottom+4,label,7,"middle")
    text_element(labels,"x-label",(left+right)/2,height-7,spec.get("x_label",xcol),8,"middle")
    ylabel=text_element(labels,"y-label",6,(top+bottom)/2,spec.get("y_label",series[0].get("unit","")),8,"middle")
    ylabel.set("transform",f"rotate(-90 6 {(top+bottom)/2})")
    lx=left
    for si,s in enumerate(series if spec.get('legend',True) else []):
        needed=8+text_width(s["label"],8)
        if lx+needed>right:
            raise ValueError("Legend too wide; split panels or use a larger canvas")
        if kind=='bar':element(legend,"rect",{"id":f"legend-swatch-{si+1}","x":lx,"y":14,"width":4,"height":3,"fill":s["color"]})
        else:
            dash=s.get('dash',('', '1.8 1', '.6 .8')[si%3])
            if kind=='line':element(legend,'path',{'id':f'legend-line-{si+1}','d':f'M{lx},15.5 H{lx+4}','stroke':s['color'],'stroke-width':.35,'stroke-dasharray':dash})
            marker=s.get('marker',('circle','square','triangle')[si%3]);r=.6
            if marker=='circle':element(legend,'circle',{'id':f'legend-mark-{si+1}','cx':lx+2,'cy':15.5,'r':r,'fill':s['color']})
            elif marker=='square':element(legend,'rect',{'id':f'legend-mark-{si+1}','x':lx+2-r,'y':15.5-r,'width':r*2,'height':r*2,'fill':s['color']})
            elif marker=='triangle':element(legend,'polygon',{'id':f'legend-mark-{si+1}','points':f'{lx+2},{15.5-r} {lx+2-r},{15.5+r} {lx+2+r},{15.5+r}','fill':s['color']})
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
    if upstream_path:
        for key,p in [('upstream_mapping',upstream_path),('upstream_source',book_path)]:
            dest=out/'sources'/p.name
            if dest.resolve()!=p.resolve():shutil.copyfile(p,dest)
            spec['source'][key]='sources/'+p.name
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
