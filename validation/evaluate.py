"""Local synthetic validation, not official cases or baseline-Agent evaluation."""
import copy
import importlib.metadata
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
from unittest.mock import patch
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parent.parent
WORK=Path(__file__).resolve().parent
SKILL=ROOT/"skill"
sys.path.insert(0,str(SKILL/"scripts"))
import common
import figure
import process_graph
import edit_svg
import plot_csv
import audit
from PIL import Image, ImageChops

results=[]
def record(name, fn):
    started=time.perf_counter()
    try:
        details=fn()
        results.append({"name":name,"passed":True,"seconds":round(time.perf_counter()-started,3),"details":details})
    except Exception as e:
        results.append({"name":name,"passed":False,"seconds":round(time.perf_counter()-started,3),"error":repr(e)})
    print(json.dumps(results[-1],ensure_ascii=False),flush=True)

def require(ok,message):
    if not ok:
        raise AssertionError(message)

def command(script,args,cwd=ROOT):
    p=subprocess.run([sys.executable,"-B",str(script),*map(str,args)],cwd=cwd,capture_output=True,text=True,timeout=90)
    require(p.returncode==0,p.stdout[-3000:]+p.stderr[-1000:])
    return p.stdout.strip()

base=common.load_json(SKILL/"examples/apparatus.json")
basepath=SKILL/"examples"
def bad(name, mutate, fragment):
    def check():
        spec=copy.deepcopy(base)
        mutate(spec)
        _,r=figure.validate(spec,basepath)
        require(any(fragment.lower() in e.lower() for e in r["errors"]),str(r["errors"]))
        return r["errors"]
    record(name,check)

def positive_apparatus():
    stdout=command(SKILL/"scripts/figure.py",["build","--spec",SKILL/"examples/apparatus.json","--out",WORK/"apparatus"])
    root=common.parse_svg(WORK/"apparatus/figure.svg").getroot()
    ids=common.svg_ids(root)
    for e,c in zip(base["edges"],base["claims"]):
        n=ids[e["id"]]
        require(n.get("data-source")==c["subject"] and n.get("data-target")==c["object"],e["id"])
        require(n.get("data-source-port")==c["source_port"] and n.get("data-target-port")==c["target_port"],e["id"])
        require(n.get("marker-end"),"Missing arrow")
    exp=common.load_json(WORK/"apparatus/export-checks.json")
    require(exp["checks"]["fonts"]["all_embedded"] is True,"Font not embedded")
    require(exp["checks"]["png"]["matches_expected_dimensions"] and exp["checks"]["pdf"]["matches_expected_dimensions"],"Size mismatch")
    require(not exp["checks"]["font_discovery"]["substitutions"],"Font substitution")
    require(len([e for e in root.iter() if e.tag==f"{{{common.SVG}}}text"])>6,"No editable labels")
    return {"directed_connections":6,"named_ports":len([e for e in root.iter() if e.get("data-port")]),"exports":exp["checks"]}
record("apparatus_source_bound_svg_pdf_png",positive_apparatus)

bad("reject_direction_drift",lambda s:s["edges"][0].update(source="pump"),"disagrees")
bad("reject_unknown_port",lambda s:s["claims"][0].update(target_port="missing"),"unknown target port")
bad("reject_inlet_used_as_outlet",lambda s:s["nodes"][0]["ports"]["out"].update(direction="in"),"contradicts")
bad("reject_medium_mismatch",lambda s:s["claims"][0].update(medium="oil"),"medium differs")
bad("reject_missing_interface",lambda s:s["claims"][0].pop("target_port"),"both named")
bad("reject_unexplained_recycle",lambda s:s["claims"][4].pop("condition"),"recycle needs")
bad("reject_missing_claim_in_diagram",lambda s:s["edges"].pop(0),"not drawn")
bad("reject_wrong_source_locator",lambda s:s["evidence"][0]["locator"].update(start=7),"excerpt not found")
bad("reject_missing_source",lambda s:s["sources"][0].update(path="absent.txt"),"file is missing")
bad("reject_source_version_drift",lambda s:s["sources"][0].update(sha256="0"*64),"SHA256 differs")
bad("reject_canvas_overflow",lambda s:s["nodes"][0].update(x=-2),"outside")
bad("reject_node_overlap",lambda s:s["nodes"][1].update(x=20),"overlap")
bad("reject_route_through_own_module",lambda s:s["edges"][0].update(via=[[20,36],[55,36]]),"interior")

fixtures=WORK/"fixtures"
fixtures.mkdir(exist_ok=True)
workflow_text="Synthetic example only.\nSample goes to extraction and imaging in parallel. Both are required for integration.\nThe preparation stage contains extraction and imaging.\n"
(fixtures/"workflow.txt").write_text(workflow_text,encoding="utf-8")
workflow={"case_id":"synthetic-parallel-route","title":"Parallel research route (synthetic)","canvas":{"width_mm":180,"height_mm":140,"font_family":"DejaVu Sans","dpi":300},
"sources":[{"id":"s","path":"workflow.txt","version":"synthetic v1","sha256":common.digest(fixtures/"workflow.txt")}],
"evidence":[{"id":"e","source":"s","locator":{"kind":"lines","start":2},"excerpt":"Sample goes to extraction and imaging in parallel. Both are required for integration."},{"id":"g","source":"s","locator":{"kind":"lines","start":3},"excerpt":"The preparation stage contains extraction and imaging."}],
"claims":[{"id":f"c{i}","subject":a,"predicate":"sequence","object":b,"evidence":["e"]} for i,(a,b) in enumerate([("sample","extract"),("sample","image"),("extract","integrate"),("image","integrate")])]+[{"id":"ga","subject":"stage","predicate":"contains","object":"extract","evidence":["g"]},{"id":"gb","subject":"stage","predicate":"contains","object":"image","evidence":["g"]}],
"nodes":[{"id":"sample","label":"Sample","x":8,"y":54,"w":36,"h":18,"step":"1","order":1,"evidence":["e"]},{"id":"extract","label":"Extraction","x":66,"y":28,"w":38,"h":18,"step":"2a","order":2,"group":"stage","evidence":["e"]},{"id":"image","label":"Imaging","x":66,"y":80,"w":38,"h":18,"step":"2b","order":2,"group":"stage","evidence":["e"]},{"id":"integrate","label":"Integration","x":134,"y":54,"w":38,"h":18,"step":"3","order":3,"evidence":["e"]}],
"groups":[{"id":"stage","label":"Preparation","x":58,"y":16,"w":54,"h":92,"evidence":["g"]}],
"edges":[{"id":f"edge{i}","claim":f"c{i}"} for i in range(4)],"legend":{"x":10,"y":122},"notes":[{"x":10,"y":135,"text":"Synthetic input; no sequential edge between parallel branches.","font_pt":7,"presentation_only":True}]}
common.save_json(fixtures/"workflow.json",workflow)
record("parallel_workflow_stage_and_numbering",lambda:command(SKILL/"scripts/figure.py",["build","--spec",fixtures/"workflow.json","--out",WORK/"workflow"]))
def bad_workflow(name,mutate,fragment):
    def test():
        s=copy.deepcopy(workflow)
        mutate(s)
        _,r=figure.validate(s,fixtures)
        require(any(fragment in e for e in r["errors"]),str(r))
        return r["errors"]
    record(name,test)
bad_workflow("reject_duplicate_step",lambda s:s["nodes"][2].update(step="2a"),"unique")
bad_workflow("reject_reversed_sequence",lambda s:s["nodes"][1].update(order=0),"step order")
bad_workflow("reject_false_stage_membership",lambda s:s["nodes"][1].pop("group"),"containment differs")
def cycle(s):
    s["claims"].append({"id":"loop","subject":"integrate","predicate":"dependency","object":"sample","evidence":["e"]})
    s["edges"].append({"id":"loop","claim":"loop"})
bad_workflow("reject_cycle_in_main_progression",cycle,"has a cycle")

bio=copy.deepcopy(workflow)
bio.update(case_id="synthetic-biological-semantics",title="Synthetic relationship semantics",groups=[])
(fixtures/"bio.txt").write_text("Synthetic relations only, not biological findings.\nEntity A activates B. B inhibits C. C is associated with D without a causal direction.\n",encoding="utf-8")
bio["sources"]=[{"id":"s","path":"bio.txt","version":"synthetic v1"}]
bio["evidence"]=[{"id":"e","source":"s","locator":{"kind":"lines","start":2},"excerpt":"Entity A activates B. B inhibits C. C is associated with D without a causal direction."}]
bio["nodes"]=[{"id":n,"label":n,"x":10+i*43,"y":48,"w":28,"h":18,"evidence":["e"]} for i,n in enumerate("ABCD")]
bio["claims"]=[{"id":f"c{i}","subject":a,"predicate":k,"object":b,"evidence":["e"]} for i,(a,b,k) in enumerate([("A","B","activation"),("B","C","inhibition"),("C","D","association")])]
bio["edges"]=[{"id":f"e{i}","claim":f"c{i}"} for i in range(3)]
bio["canvas"]["height_mm"]=100
bio["legend"]={"x":10,"y":82}
bio["notes"]=[{"x":10,"y":95,"text":"Synthetic semantics; not a biological claim.","font_pt":7,"presentation_only":True}]
common.save_json(fixtures/"bio.json",bio)
def bio_test():
    command(SKILL/"scripts/figure.py",["build","--spec",fixtures/"bio.json","--out",WORK/"biology"])
    ids=common.svg_ids(common.parse_svg(WORK/"biology/figure.svg").getroot())
    require(ids["e1"].get("marker-end")=="url(#sdg-inhibition)","Lost inhibition")
    require(ids["e2"].get("marker-end") is None,"Invented causal association")
    return {"activation":"arrow","inhibition":"bar","association":"undirected"}
record("biological_relation_glyphs",bio_test)

csv="sample,time,value,unit\nS1,0,4.20,mL\nS2,1,8.10,mL\nS3,2,6.30,mL\n"
(fixtures/"actual-demo.csv").write_text(csv,encoding="utf-8")
chart={"case_id":"synthetic-source-data","kind":"bar","source":{"path":"actual-demo.csv","version":"synthetic v1"},"x_column":"sample","series":[{"column":"value","label":"Volume","unit":"mL","unit_column":"unit","color":"#0072B2"}],"title":"Synthetic source data","x_label":"Sample","y_label":"Volume (mL)"}
common.save_json(fixtures/"plot.json",chart)
def chart_test():
    require(plot_csv.build(fixtures/"plot.json",WORK/"chart")=="ok","Chart failed")
    mapping=common.load_json(WORK/"chart/data-mapping.json")["marks"]
    require([x["raw_y"] for x in mapping]==["4.20","8.10","6.30"],"Original strings lost")
    ids=common.svg_ids(common.parse_svg(WORK/"chart/figure.svg").getroot())
    heights=[float(ids[f"series-1-row-{i}"].get("height")) for i in (1,2,3)]
    require(abs(heights[1]/heights[0]-8.1/4.2)<1e-9,"Bar geometry not mapped to source")
    return {"raw_values":[x["raw_y"] for x in mapping],"geometry_ratio_verified":True}
record("csv_direct_mapping_and_editable_geometry",chart_test)
def line_test():
    s=copy.deepcopy(chart);s.update(kind="line",x_column="time",x_label="Time (synthetic index)")
    common.save_json(fixtures/"line.json",s)
    return plot_csv.build(fixtures/"line.json",WORK/"line")
record("csv_line_source_order",line_test)
def missing_csv():
    (fixtures/"missing.csv").write_text(csv.replace("8.10","NaN"),encoding="utf-8")
    s=copy.deepcopy(chart);s["source"]["path"]="missing.csv"
    common.save_json(fixtures/"missing.json",s)
    try:
        plot_csv.build(fixtures/"missing.json",WORK/"missing")
    except ValueError as e:
        require("nonfinite" in str(e),str(e));return str(e)
    raise AssertionError("NaN was silently plotted")
record("reject_missing_nonfinite_data",missing_csv)
def unit_mismatch():
    s=copy.deepcopy(chart);s["series"][0]["unit"]="kg"
    common.save_json(fixtures/"wrong-unit.json",s)
    try:
        plot_csv.build(fixtures/"wrong-unit.json",WORK/"wrong-unit")
    except ValueError as e:
        require("source unit" in str(e),str(e));return str(e)
    raise AssertionError("Wrong unit accepted")
record("reject_source_unit_mismatch",unit_mismatch)
def direct_binding():
    s=copy.deepcopy(bio)
    s["sources"].append({"id":"table","path":"actual-demo.csv","version":"synthetic v1"})
    s["nodes"][0]["data"]={"source":"table","key_column":"sample","key":"S1","value_column":"value","unit_column":"unit"}
    checked,r=figure.validate(s,fixtures)
    require(not r["errors"],str(r["errors"]))
    require(checked["nodes"][0]["display_label"]=="A\n4.20 mL","Binding lost exact unit/value")
    return r["data_mappings"]
record("node_csv_binding_retains_raw_value_and_unit",direct_binding)

original=fixtures/"original.svg"
original.write_text('''<svg xmlns="http://www.w3.org/2000/svg" width="160mm" height="90mm" viewBox="0 0 160 90" font-family="DejaVu Sans"><!-- preserve comment --><rect width="160" height="90" fill="white"/><g id="panel" transform="translate(10 10)"><rect id="box" x="10" y="15" width="60" height="35" fill="#E6F0F4" stroke="#385568"/><text id="label" x="15" y="35" font-size="5"><tspan id="name">Pump</tspan><tspan dy="-2" font-size="3">n</tspan></text></g><g id="stable"><circle cx="120" cy="45" r="15" fill="#B8DDD0"/><text x="120" y="46" text-anchor="middle" font-size="5">Keep</text></g></svg>''',encoding="utf-8")
(fixtures/"edit-order.txt").write_text("Synthetic local edit request.\nChange Pump to Pump P1; preserve the superscript, colors, geometry and other panel.\n",encoding="utf-8")
edit={"case_id":"synthetic-local-edit","expected_sha256":common.digest(original),"sources":[{"id":"order","path":"edit-order.txt","version":"synthetic v1"}],"evidence":[{"id":"e","source":"order","locator":{"kind":"lines","start":2},"excerpt":"Change Pump to Pump P1"}],"operations":[{"op":"set_text","target":"name","expected":"Pump","text":"Pump P1","evidence":["e"],"reason":"Requested label correction"}]}
common.save_json(fixtures/"patch.json",edit)
def edit_test():
    r=edit_svg.apply_patch(original,edit,fixtures,WORK/"edited")
    require(r["status"]=="ok",str(r))
    changes=common.load_json(WORK/"edited/changes.json")
    require(changes["source_preserved_byte_for_byte"] and not changes["unexpected_changes"],"Original changed")
    require("stable" in changes["unchanged_subtree_ids"] and "box" in changes["unchanged_subtree_ids"],"Unrelated subtree changed")
    a,b=Image.open(WORK/"edited/original.png").convert("RGB"),Image.open(WORK/"edited/figure.png").convert("RGB")
    bbox=ImageChops.difference(a,b).getbbox()
    require(bbox and bbox[2]<100/160*a.width,"Difference extends to protected right panel")
    return {"changed_pixel_bbox":bbox,"original_sha256_preserved":True,"unexpected_changes":[]}
record("source_preserving_edit_with_rendered_diff",edit_test)
def stale_patch():
    e=copy.deepcopy(edit);e["expected_sha256"]="0"*64
    try:
        edit_svg.apply_patch(original,e,fixtures,WORK/"stale")
    except ValueError as exc:
        return str(exc)
    raise AssertionError("Stale patch accepted")
record("reject_stale_edit",stale_patch)

def portable(kind,folder,specname):
    with tempfile.TemporaryDirectory(prefix="apparatus-portable-") as d:
        copied=Path(d)/"bundle"
        shutil.copytree(WORK/folder,copied)
        if kind=="edit_svg":
            args=["--source","original.svg","--patch",specname,"--out","rebuilt"]
        elif kind=="figure":
            args=["build","--spec",specname,"--out","rebuilt"]
        else:
            args=["--spec",specname,"--out","rebuilt"]
        command(copied/"reproduce"/(kind+".py"),args,copied)
        old,new=Image.open(copied/"figure.png").convert("RGB"),Image.open(copied/"rebuilt/figure.png").convert("RGB")
        require(old.size==new.size and ImageChops.difference(old,new).getbbox() is None,"Relocated render changed")
        return {"relocated_outside_project":True,"pixel_identical":True}
record("portable_diagram_rebuild",lambda:portable("figure","apparatus","figure.source.json"))
record("portable_edit_replay",lambda:portable("edit_svg","edited","applied-patch.json"))
record("portable_chart_rebuild",lambda:portable("plot_csv","chart","plot.source.json"))

def absent_font():
    target=fixtures/"absent-font.svg"
    target.write_text(original.read_text().replace("DejaVu Sans","ImpossibleFont_9034312d"),encoding="utf-8")
    r=common.export_svg(target,WORK/"absent-font",150,("pdf","png"))
    require(r["status"]=="partial" and r["checks"]["font_discovery"]["substitutions"],str(r))
    return r["limitations"]
record("font_substitution_is_explicit_partial",absent_font)
def absent_exporter():
    out=WORK/"absent-exporter";out.mkdir(exist_ok=True)
    old=out/(original.stem+".png");old.write_text("stale prior file")
    with patch.object(common,"available_module",return_value=False),patch.object(common.shutil,"which",return_value=None):
        r=common.export_svg(original,out,150,("png",))
    require(r["status"]=="partial" and not old.exists(),str(r))
    return {"status":r["status"],"stale_file_not_reused":True}
record("missing_exporter_preserves_honesty",absent_exporter)
def false_complete():
    r=audit.check_result({"case_id":"real","output_contract":["case_id","status","main_result"]},{"case_id":"wrong","status":"complete"},WORK/"stale")
    require(any("case_id" in e for e in r["errors"]) and any("main_result" in e for e in r["errors"]) and any("review" in e for e in r["errors"]),str(r))
    return r["errors"]
record("result_contract_and_false_completion_gate",false_complete)

def package_check():
    r=audit.check_package(SKILL)
    require(r["status"]=="passed",str(r))
    import re
    for p in SKILL.rglob("*.md"):
        for href in re.findall(r"\]\(([^)]+)\)",p.read_text()):
            if "://" not in href and not href.startswith("#"):
                require((p.parent/href.split("#")[0]).exists(),f"Broken link {p.name}: {href}")
    return {"file_count":r["file_count"],"total_bytes":r["total_bytes"],"local_links":"valid"}
record("package_and_documentation_links",package_check)

summary={"scope":"Synthetic local mechanical and reproducibility tests, not official cases and not a baseline-Agent benchmark","passed":sum(r["passed"] for r in results),"total":len(results),"results":results,"environment":{"python":sys.version,"packages":{name:importlib.metadata.version(name) for name in ("CairoSVG","Pillow","PyMuPDF","jsonschema")}}}
common.save_json(WORK/"evaluation-results.json",summary)
print(json.dumps({"passed":summary["passed"],"total":summary["total"]}))
sys.exit(0 if all(r["passed"] for r in results) else 1)
