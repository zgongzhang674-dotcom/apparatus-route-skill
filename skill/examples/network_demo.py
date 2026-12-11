"""Minimal synthetic call to the anchored semantic network interface."""
import argparse
from pathlib import Path
import sys
S=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(S/'scripts'))
import network
from common import save_json,digest
p=argparse.ArgumentParser();p.add_argument('--out',required=True);a=p.parse_args()
out=Path(a.out).resolve();out.mkdir(parents=True,exist_ok=True)
source=S/'examples/network-source.txt'
refs={'claims':['f'],'evidence':['e']}
spec={'case_id':'synthetic-network-demo','title':'Synthetic process example',
 'canvas':{'width_mm':120,'height_mm':80,'font_family':'DejaVu Sans','dpi':300},
 'sources':[{'id':'synthetic','path':str(source),'sha256':digest(source),'version':'synthetic demo'}],
 'evidence':[{'id':'e','source':'synthetic','locator':{'kind':'lines','start':2},'excerpt':'Input A is converted to product B through process P; regulator R inhibits P.'}],
 'claims':[{'id':'f','statement':'Synthetic A to B conversion is inhibited by R at process P.','evidence':['e']}],
 'nodes':[dict(id='A',label='Input A',box=[10,35,28,12],kind='small_molecule',**refs),
          dict(id='P',label='',box=[57,39,4,4],kind='process',**refs),
          dict(id='B',label='Product B',box=[82,35,28,12],kind='small_molecule',**refs),
          dict(id='R',label='Regulator R',box=[42,9,34,12],kind='protein',**refs)],
 'links':[dict(id='consume',source='A',target='P',kind='conversion',**refs),
          dict(id='produce',source='P',target='B',kind='conversion',**refs),
          dict(id='regulate',source='R',target='P',kind='inhibition',source_port='S',target_port='N',**refs)],
 'legend':{'x':12,'y':65,'items':[{'kind':'conversion','label':'Conversion','at':[12,65]},{'kind':'inhibition','label':'Inhibition','at':[67,65]}]}}
save_json(out/'input.json',spec);result=network.build(out/'input.json',out)
print(result['status'])
