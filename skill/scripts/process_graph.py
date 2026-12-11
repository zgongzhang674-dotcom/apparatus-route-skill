"""Apparatus ports and workflow invariants, independent of visual layout.

These checks detect transcription/connection drift, not scientific entailment.
"""
import math
import re

FLOW_TYPES = {"material", "energy", "signal", "waste", "recycle"}
STYLES = {
    "material": ("#0072B2", ""), "energy": ("#C77900", "3 1"),
    "signal": ("#7B4EA3", "1 1"), "waste": ("#666666", "3 1 1 1"),
    "recycle": ("#008267", ""), "dependency": ("#385568", "3 1"),
}


def finite(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def named_port(node, name):
    p = node["ports"][name]
    x, y, w, h = (node[k] for k in ("x", "y", "w", "h"))
    offset = p.get("offset", .5)
    return {"N": [x+w*offset, y], "S": [x+w*offset, y+h],
            "W": [x, y+h*offset], "E": [x+w, y+h*offset]}[p["side"]]


def check_process(spec):
    errors, warnings, connections = [], [], []
    nodes = {n.get("id"): n for n in spec.get("nodes", [])}
    evidence = {e.get("id") for e in spec.get("evidence", [])}
    claims = {c.get("id"): c for c in spec.get("claims", [])}
    used = {e.get("claim") for e in spec.get("edges", [])}
    omitted = {o.get("id"): o for o in spec.get("omitted_claims", [])}
    for cid, c in claims.items():
        if c.get("predicate") == "contains":
            continue
        if c.get("subject") not in nodes or c.get("object") not in nodes:
            errors.append(f"Claim {cid}: endpoints must refer to real scene entities")
        if cid not in used:
            if cid not in omitted or not omitted[cid].get("reason"):
                errors.append(f"Claim {cid}: not drawn; explicitly document omissions instead of silently dropping it")
            else:
                warnings.append(f"Omitted claim {cid}: {omitted[cid]['reason']}; assess completion against the task")
    step_ids = set()
    for nid, n in nodes.items():
        if "step" in n:
            step = str(n["step"])
            if step in step_ids or not step.strip():
                errors.append(f"{nid}: step labels must be nonempty and unique; distinguish parallel branches")
            step_ids.add(step)
            if not finite(n.get("order")):
                errors.append(f"{nid}: numbered steps need an explicit finite order rank")
        ports = n.get("ports", {})
        if not isinstance(ports, dict):
            errors.append(f"{nid}: ports must be a named dictionary")
            continue
        if ports and n.get("shape", "rect") != "rect":
            errors.append(f"{nid}: named ports currently require a rectangular module boundary")
        for name, p in ports.items():
            if not isinstance(p, dict):
                errors.append(f"{nid}.{name}: invalid port definition")
                continue
            if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", name):
                errors.append(f"{nid}: use stable ASCII port names")
            if p.get("side") not in {"N", "E", "S", "W"} or not finite(p.get("offset", .5)) or not 0 < p.get("offset", .5) < 1:
                errors.append(f"{nid}.{name}: needs side N/E/S/W and offset strictly between 0 and 1")
            if p.get("direction") not in {"in", "out", "io", "unknown"}:
                errors.append(f"{nid}.{name}: direction must be in/out/io/unknown")
            if p.get("direction") == "unknown":
                warnings.append(f"{nid}.{name}: interface direction unresolved; do not claim a verified apparatus connection")
            if not p.get("evidence") or any(e not in evidence for e in p.get("evidence", [])):
                errors.append(f"{nid}.{name}: interface evidence is required")
    adjacency = {nid: [] for nid in nodes}
    for e in spec.get("edges", []):
        eid, c = e.get("id"), claims.get(e.get("claim"), {})
        source, target, kind = c.get("subject"), c.get("object"), c.get("predicate")
        for field in ("source_port", "target_port", "medium", "condition"):
            if field in e and field in c and e[field] != c[field]:
                errors.append(f"{eid}: {field} differs from the source claim")
            if field in c:
                e[field] = c[field]
        if source not in nodes or target not in nodes:
            continue
        if kind in FLOW_TYPES and (nodes[source].get("ports") or nodes[target].get("ports") or spec.get("require_ports")):
            if not e.get("source_port") or not e.get("target_port"):
                errors.append(f"{eid}: both named interfaces required; do not infer missing apparatus ports")
        for end, nid, allowed in (("source", source, {"out", "io"}), ("target", target, {"in", "io"})):
            pname = e.get(end+"_port")
            if pname:
                p = nodes[nid].get("ports", {}).get(pname)
                if not isinstance(p, dict):
                    errors.append(f"{eid}: unknown {end} port {nid}.{pname}")
                    continue
                if p.get("direction") not in allowed:
                    errors.append(f"{eid}: {end} port direction {p.get('direction')} contradicts the flow")
                if p.get("medium") and e.get("medium") != p["medium"]:
                    errors.append(f"{eid}: medium differs from {nid}.{pname}")
        if kind == "recycle" and not e.get("condition"):
            errors.append(f"{eid}: recycle needs the source-described continuous/conditional return condition")
        if kind in {"sequence", "dependency"}:
            adjacency[source].append(target)
            a, b = nodes[source].get("order"), nodes[target].get("order")
            if finite(a) and finite(b) and a >= b:
                errors.append(f"{eid}: sequence/dependency conflicts with step order; use a separate explicit recycle relation for return flow")
        connections.append({"edge": eid, "source": source, "source_port": e.get("source_port"),
                            "relation": kind, "target": target, "target_port": e.get("target_port"),
                            "medium": e.get("medium"), "condition": e.get("condition"), "claim": e.get("claim")})
    visiting, done = set(), set()
    def visit(n):
        if n in visiting:
            return True
        if n in done:
            return False
        visiting.add(n)
        if any(visit(m) for m in adjacency[n]):
            return True
        visiting.remove(n)
        done.add(n)
        return False
    if any(visit(n) for n in nodes if n not in done):
        errors.append("Sequence/dependency graph has a cycle; distinguish the main progression from explicit return flow")
    return {"errors": errors, "warnings": warnings, "connections": connections,
            "scope": "Source ledger consistency, interface directions, medium labels, claim coverage and progression DAG. No experimental feasibility or scientific truth inferred."}
