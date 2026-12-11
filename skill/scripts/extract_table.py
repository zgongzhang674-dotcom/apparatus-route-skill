#!/usr/bin/env python3
"""Read explicit XLSX cells into CSV and preserve a cell-level source map.

Read only: never writes the workbook, recalculates formulas or infers blank values.
Requires openpyxl only for this path. Units/row selection must come from the source.
"""
import argparse
import csv
from datetime import date,datetime
import json
import math
from pathlib import Path
import shutil
import sys
from common import digest,load_json,save_json


def extract(spec_path,out):
    import openpyxl
    from openpyxl.utils.cell import column_index_from_string
    spec_path=Path(spec_path).resolve();out=Path(out).resolve();spec=load_json(spec_path)
    source=(spec_path.parent/spec['source']['path']).resolve();sha=digest(source)
    if spec['source'].get('sha256',sha)!=sha:raise ValueError('Workbook source hash mismatch')
    raw=openpyxl.load_workbook(source,read_only=True,data_only=False)
    cached=openpyxl.load_workbook(source,read_only=True,data_only=True)
    sheet=spec['sheet']
    if sheet not in raw.sheetnames:raise ValueError('Select an actual worksheet; available: '+str(raw.sheetnames))
    s=raw[sheet];v=cached[sheet]
    start,end=spec['first_row'],spec['last_row']
    if not 1<=start<=end<=s.max_row:raise ValueError('Explicit row selection is outside worksheet')
    cols=spec['columns'];names=[c['name'] for c in cols]
    if not cols or len(names)!=len(set(names)) or any(not n for n in names):raise ValueError('Unique output column names required')
    indices=[column_index_from_string(c['column']) for c in cols]
    if max(indices)>s.max_column:raise ValueError('Selected column is outside worksheet')
    for c in cols:
        if not c.get('meaning_source'):raise ValueError('Explain source header/caption for each column and unit')
        if c.get('header_cell') and s[c['header_cell']].value!=c.get('expected_header'):
            raise ValueError('Header differs from the inspected workbook: '+c['header_cell'])
    matrix=[];cells=[]
    actual=zip(s.iter_rows(min_row=start,max_row=end,max_col=max(indices)),v.iter_rows(min_row=start,max_row=end,max_col=max(indices)))
    for row_number,(r,values) in enumerate(actual,start):
        output=[]
        for c,ci in zip(cols,indices):
            cell=r[ci-1];val=values[ci-1].value
            coordinate=f"{c['column']}{row_number}"
            if cell.data_type=='e' or values[ci-1].data_type=='e':raise ValueError('Excel error at '+cell.coordinate)
            if cell.data_type=='f' and val is None:raise ValueError('No cached formula result at '+cell.coordinate+'; recalculate in the source engine first')
            if val is None and not c.get('allow_blank',False):raise ValueError('Missing cell '+cell.coordinate+'; not zero')
            if c.get('type','number')=='number' and (not isinstance(val,(float,int)) or isinstance(val,bool) or not math.isfinite(val)):
                raise ValueError('Expected a finite source number at '+cell.coordinate)
            rendered=val.isoformat() if isinstance(val,(date,datetime)) else '' if val is None else str(val)
            output.append(rendered)
            cells.append({'csv_row':row_number-start+1,'csv_column':c['name'],'sheet':sheet,'cell':coordinate,
                'source_type':cell.data_type,'source_value':cell.value,'cached_value':val,'csv_value':rendered,
                'unit':c.get('unit'),'meaning_source':c['meaning_source']})
        matrix.append(output)
    raw.close();cached.close()
    out.mkdir(parents=True,exist_ok=True)
    with (out/'data.csv').open('w',encoding='utf-8',newline='') as f:
        writer=csv.writer(f);writer.writerow(names);writer.writerows(matrix)
    dest=out/'sources'/source.name;dest.parent.mkdir(exist_ok=True)
    if source!=dest:shutil.copyfile(source,dest)
    spec['source'].update(path='sources/'+source.name,sha256=sha)
    save_json(out/'extract.source.json',spec)
    save_json(out/'cell-mapping.json',{'source_sha256':sha,'csv_sha256':digest(out/'data.csv'),'sheet':sheet,
        'rows':len(matrix),'cells':cells,'formula_policy':'Uses cached values as supplied; does not prove cache freshness. Formulas retained in mapping; source engine recalculation required if stale.',
        'selection_reason':spec.get('selection_reason'),'transformations':'Explicit cell selection and serialization only; no aggregation, fit, sort, imputation or unit conversion.'})
    runtime=out/'reproduce';runtime.mkdir(exist_ok=True)
    for name in ('extract_table.py','common.py'):
        p=Path(__file__).parent/name
        if p.resolve()!=(runtime/name).resolve():shutil.copyfile(p,runtime/name)
    (out/'REPRODUCE.txt').write_text('python -B reproduce/extract_table.py --spec extract.source.json --out rebuilt\n',encoding='utf-8')
    return {'rows':len(matrix),'cells':len(cells),'status':'extracted_source_review_required'}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--spec',required=True);p.add_argument('--out',required=True)
    a=p.parse_args()
    try:print(json.dumps(extract(a.spec,a.out)))
    except Exception as e:
        save_json(Path(a.out)/'failure.json',{'status':'failed','error':str(e)});print(str(e),file=sys.stderr);sys.exit(2)
