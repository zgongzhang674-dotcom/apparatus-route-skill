#!/usr/bin/env python3
"""Source-bound mechanism diagrams with anchored, semantically typed connectors.

This is a drawing notation, not a pathway database or a full SBGN implementation.
The author supplies every scientific entity, relationship, compartment and route.
"""
import argparse
import copy
import math
from pathlib import Path
import sys
from common import load_json, save_json
import scene
from scene_api import primitive, rect, circle, path, text, group

INK = '#233340'
STYLES = {
    'conversion': ('#233340', 'end', None, None),
    'transport': ('#0072B2', 'end', None, '1.4 0.8'),
    'stimulation': ('#007E75', None, 'stimulation', None),
    'inhibition': ('#B85C19', None, 'inhibition', None),
    'association': ('#8053A0', None, None, None),
}


def anchor(n, port):
    if isinstance(port, str):
        port = {'side': port}
    side, t = port['side'], port.get('offset', .5)
    if side not in 'NESW' or len(side) != 1 or not .1 <= t <= .9:
        raise ValueError('A port needs N/E/S/W and offset in [0.1, 0.9]')
    x, y, w, h = n['box']
    if side in 'NS':
        p = [x+w*t, y if side == 'N' else y+h]
    else:
        p = [x+w if side == 'E' else x, y+h*t]
    if n.get('kind', 'protein') in {'small_molecule', 'sink'}:
        if side in 'NS':
            p[1] = y+h/2 + (-1 if side == 'N' else 1)*h/2*math.sqrt(1-(2*t-1)**2)
        else:
            p[0] = x+w/2 + (1 if side == 'E' else -1)*w/2*math.sqrt(1-(2*t-1)**2)
    return p, {'N': [0,-1], 'E': [1,0], 'S': [0,1], 'W': [-1,0]}[side]


def line_glyph(ident, points, kind):
    if kind not in STYLES:
        raise ValueError('Unknown connection semantics: ' + str(kind))
    color, arrow, terminal, dash = STYLES[kind]
    obj = path(ident, 'M'+' L'.join(f'{x:g},{y:g}' for x,y in points), color, .42, arrow=arrow, dash=dash)
    if terminal:
        obj['terminal'] = terminal
    return obj


def inside_segment(a, b, box):
    """Conservative line/axis-aligned rectangle intersection, with 0.25mm inset."""
    x,y,w,h=box
    lo,hi=0.,1.
    for p,d,mn,mx in ((a[0],b[0]-a[0],x+.25,x+w-.25),(a[1],b[1]-a[1],y+.25,y+h-.25)):
        if abs(d)<1e-9:
            if not mn < p < mx:return False
        else:
            t1,t2=sorted(((mn-p)/d,(mx-p)/d))
            lo,hi=max(lo,t1),min(hi,t2)
            if lo>=hi:return False
    return True


def route_contacts(routes):
    """Report crossing/overlapping segments; no automatic bridge or inferred junction."""
    found=[]
    cross=lambda u,v:u[0]*v[1]-u[1]*v[0]
    for i,a in enumerate(routes):
        for b in routes[i+1:]:
            for p,q in zip(a['points'],a['points'][1:]):
                for r,s in zip(b['points'],b['points'][1:]):
                    u=[q[k]-p[k] for k in range(2)];v=[s[k]-r[k] for k in range(2)];w=[r[k]-p[k] for k in range(2)]
                    den=cross(u,v)
                    if abs(den)>1e-8:
                        t,z=cross(w,v)/den,cross(w,u)/den
                        if not (0<=t<=1 and 0<=z<=1):continue
                        pt=[p[k]+t*u[k] for k in range(2)]
                        # Shared named terminal only; a common bend is not a junction.
                        if any(a[ka]==b[kb] and math.dist(pt,a['points'][ia])<.1 and math.dist(pt,b['points'][ib])<.1 for ka,ia in [('source',0),('target',-1)] for kb,ib in [('source',0),('target',-1)]):continue
                        kind='crossing'
                    elif abs(cross(w,u))<1e-8:
                        axis=0 if abs(u[0])>=abs(u[1]) else 1
                        lo=max(min(p[axis],q[axis]),min(r[axis],s[axis]));hi=min(max(p[axis],q[axis]),max(r[axis],s[axis]))
                        if hi-lo<.2:continue
                        pt=[p[k]+((lo+hi)/2-p[axis])/u[axis]*u[k] for k in range(2)];kind='overlap'
                    else:continue
                    record={'connections':[a['id'],b['id']],'kind':kind,'at_mm':[round(v,3) for v in pt]}
                    if record not in found:found.append(record)
    return found


def compile_network(spec):
    out = {k:copy.deepcopy(v) for k,v in spec.items() if k not in {'nodes','links','compartments','legend','annotations'}}
    out['objects'] = []
    objects, issues = out['objects'], []
    nodes = {}
    for n in spec['nodes']:
        if n['id'] in nodes:raise ValueError('Duplicate scientific node ID')
        if len(n['box'])!=4 or not all(isinstance(v,(float,int)) and math.isfinite(v) for v in n['box']) or min(n['box'][2:])<=0:
            raise ValueError('Each node needs a finite positive box')
        nodes[n['id']]=n
        x,y,w,h=n['box'];canvas=spec['canvas']
        if min(x,y)<0 or x+w>canvas['width_mm'] or y+h>canvas['height_mm']:
            raise ValueError('Node extends beyond canvas: '+n['id'])
    values=list(nodes.values())
    for i,a in enumerate(values):
        x,y,w,h=a['box']
        for b in values[i+1:]:
            xx,yy,ww,hh=b['box']
            if min(x+w,xx+ww)>max(x,xx) and min(y+h,yy+hh)>max(y,yy):
                issues.append({'overlapping_nodes':[a['id'],b['id']]})
    for c in spec.get('compartments', []):
        x,y,w,h=c['box']
        g=group(c['id'],[rect(c['id']+'-boundary',x,y,w,h,c.get('fill','#F4F7FA'),'#8293A0',.3,3),
            text(c['id']+'-label',*c.get('label_at',[x+3,y+5]),c['label'],8,bold=True)],c['claims'],c['evidence'])
        objects.append(g)
    for n in nodes.values():
        if n.get('compartment'):
            c=next((c for c in spec.get('compartments',[]) if c['id']==n['compartment']),None)
            if not c:raise ValueError('Unknown compartment for '+n['id'])
            x,y,w,h=n['box'];a,b,cw,ch=c['box']
            if not (x>=a and y>=b and x+w<=a+cw and y+h<=b+ch):
                raise ValueError('Node outside its stated compartment: '+n['id'])
    connector_objects=[]
    routes=[]
    for edge in spec['links']:
        s,t=nodes[edge['source']],nodes[edge['target']]
        a,da=anchor(s,edge.get('source_port','E'))
        b,db=anchor(t,edge.get('target_port','W'))
        target_anchor=list(b)
        gap=edge.get('terminal_gap_mm',1 if edge['kind']=='inhibition' else .4 if edge['kind']=='stimulation' else 0)
        if not isinstance(gap,(int,float)) or not math.isfinite(gap) or not 0<=gap<=2:raise ValueError('Terminal gap must be 0 to 2 mm')
        b=[b[k]+gap*db[k] for k in range(2)]
        points=[a]+edge.get('via',[])+[b]
        if any(len(p)!=2 or not all(isinstance(v,(int,float)) and math.isfinite(v) for v in p) for p in points):
            raise ValueError('Invalid route coordinates: '+edge['id'])
        if any(math.dist(p,q)<.05 for p,q in zip(points,points[1:])):
            raise ValueError('Zero length route segment: '+edge['id'])
        if sum((points[1][i]-a[i])*da[i] for i in range(2))<=0 or sum((points[-2][i]-b[i])*db[i] for i in range(2))<=0:
            raise ValueError('Route enters a node through its interior; fix ports or via: '+edge['id'])
        collisions=[]
        for nid,n in nodes.items():
            segments=list(zip(points,points[1:]))
            if any(inside_segment(p,q,n['box']) for p,q in segments):collisions.append(nid)
        if collisions:issues.append({'connection':edge['id'],'crosses_node_boxes':collisions})
        item=line_glyph(edge['id'],points,edge['kind'])
        item.update(claims=edge['claims'],evidence=edge['evidence'],
            relation={'claim':edge['claims'][0],'source':edge['source'],'target':edge['target']})
        if edge.get('bridge_over'):
            # Explicit layout decision, never an inferred connection. Only use on a
            # uniform background of the specified color, after reviewing crossings.
            if any(i not in {e['id'] for e in spec['links']} for i in edge['bridge_over']):raise ValueError('Bridge names an unknown connection')
            if any(i not in {r['id'] for r in routes} for i in edge['bridge_over']):raise ValueError('Draw crossed connections before the bridge-owning connection')
            trial={'id':edge['id'],'source':edge['source'],'target':edge['target'],'points':points}
            contacts=[c for c in route_contacts(routes+[trial]) if edge['id'] in c['connections'] and any(i in c['connections'] for i in edge['bridge_over'])]
            if not contacts or any(c['kind']=='overlap' for c in contacts):raise ValueError('Bridges require point crossings, not overlaps or nonexistent contacts')
            for j,c in enumerate(contacts):
                pt=c['at_mm']
                seg=next(((p,q) for p,q in zip(points,points[1:]) if abs(math.dist(p,pt)+math.dist(pt,q)-math.dist(p,q))<.02),None)
                if not seg:raise ValueError('Crossing point not on the route')
                p,q=seg;d=math.dist(p,q);u=[(q[k]-p[k])/d for k in range(2)]
                ends=[[pt[k]+a*u[k] for k in range(2)] for a in [-1.2,1.2]]
                halo=path(edge['id']+f'-crossing-clearance-{j}','M'+' L'.join(f'{x:g},{y:g}' for x,y in ends),edge.get('bridge_background','#FFFFFF'),1.5)
                halo.update(claims=edge['claims'],evidence=edge['evidence']);connector_objects.append(halo)
        connector_objects.append(item)
        if edge.get('label'):
            if not edge.get('label_at'):raise ValueError('Explicit label_at avoids guessing label placement')
            lx,ly=edge['label_at']
            label=text(edge['id']+'-label',lx,ly,edge['label'],edge.get('font_pt',7.5),anchor='middle')
            label.update(claims=edge['claims'],evidence=edge['evidence'])
            connector_objects.append(label)
        routes.append({'id':edge['id'],'source':edge['source'],'target':edge['target'],'kind':edge['kind'],
            'points':points,'target_anchor':target_anchor,'terminal_gap_mm':gap,'bridge_over':edge.get('bridge_over',[]),'source_port':edge.get('source_port','E'),'target_port':edge.get('target_port','W')})
    objects.extend(connector_objects)
    for n in nodes.values():
        i=n['id'];x,y,w,h=n['box'];kind=n.get('kind','protein');fill=n.get('fill','#FFFFFF')
        if kind in {'protein','process','rna'}:
            rx=2 if kind=='protein' else 0
            shape=rect(i+'-shape',x,y,w,h,fill,INK,.35,rx)
            if kind=='rna':shape=path(i+'-shape',f'M{x},{y} H{x+w} V{y+h-2} Q{x+w},{y+h} {x+w-2},{y+h} H{x+2} Q{x},{y+h} {x},{y+h-2} Z',INK,.35,fill)
        elif kind=='complex':
            shape=primitive('polygon',i+'-shape',points=f'{x+2},{y} {x+w-2},{y} {x+w},{y+2} {x+w},{y+h-2} {x+w-2},{y+h} {x+2},{y+h} {x},{y+h-2} {x},{y+2}',fill=fill,stroke=INK,**{'stroke-width':.35})
        elif kind in {'small_molecule','sink'}:
            shape=primitive('ellipse',i+'-shape',cx=x+w/2,cy=y+h/2,rx=w/2,ry=h/2,fill=fill,stroke=INK,**{'stroke-width':.35})
        else:raise ValueError('Unknown node kind: '+kind)
        children=[shape]
        label=n.get('label',i)
        if not label and kind!='process':raise ValueError('Only process junctions may omit a label')
        lines=label.split('\n') if label else [];pt=n.get('font_pt',8);step=pt*25.4/72*1.25
        if len(lines)*step>h-2:raise ValueError('Node too short for its label: '+i)
        # Approximation only; actual PDF text bounding boxes must still be inspected.
        for j,line in enumerate(lines):
            estimate=sum(1 if ord(c)>0x2e80 else .6 for c in line)*pt*25.4/72
            if estimate>w-2:raise ValueError('Node too narrow for its label; wrap or enlarge: '+i)
            children.append(text(i+f'-text-{j}',x+w/2,y+h/2+(j-(len(lines)-1)/2)*step+pt*25.4/72*.32,line,pt,anchor='middle'))
        objects.append(group(i,children,n['claims'],n['evidence'],n.get('label',i)))
    for a in spec.get('annotations',[]):
        objects.append(a)
    if spec.get('legend'):
        lg=spec['legend'];children=[]
        for j,item in enumerate(lg['items']):
            x,y=item.get('at',[lg['x'],lg['y']+j*6])
            children.extend([line_glyph(f'key-{j}',[[x,y],[x+8,y]],item['kind']),text(f'key-text-{j}',x+11,y+1,item['label'],7.5)])
        objects.append(group('connection-key',children,presentation_only=True))
    out['network_geometry']={'routes':routes,'warnings':issues,'route_contacts':route_contacts(routes),
        'scope':'Named ports follow node boxes; segment intersections are conservative. Inspect routing, arrow meaning and label collisions visually.'}
    return out


def build(spec_path,out,formats=('pdf','png')):
    spec_path=Path(spec_path).resolve();out=Path(out).resolve()
    spec=load_json(spec_path);compiled=compile_network(spec)
    for s in compiled['sources']:s['path']=str((spec_path.parent/s['path']).resolve())
    out.mkdir(parents=True,exist_ok=True)
    save_json(out/'network.compiled.json',compiled)
    save_json(out/'network-geometry.json',compiled['network_geometry'])
    result=scene.build(out/'network.compiled.json',out,formats)
    # Preserve the concise semantic authoring source, not only expanded primitives.
    portable=copy.deepcopy(spec);portable['sources']=load_json(out/'figure.source.json')['sources']
    save_json(out/'network.source.json',portable)
    import shutil
    for name in ('network.py','scene_api.py'):
        origin=Path(__file__).parent/name;dest=out/'reproduce'/name
        if origin.resolve()!=dest.resolve():shutil.copyfile(origin,dest)
    (out/'REPRODUCE.txt').write_text('python -B reproduce/network.py --spec network.source.json --out rebuilt\n',encoding='utf-8')
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--spec',required=True);p.add_argument('--out',required=True)
    a=p.parse_args()
    try:
        result=build(a.spec,a.out)
        print('Built editable mechanism; scientific and visual review still required.')
        if result['status']!='ok':sys.exit(3)
    except Exception as e:
        save_json(Path(a.out)/'failure.json',{'status':'failed','error':str(e)});print(str(e),file=sys.stderr);sys.exit(2)
