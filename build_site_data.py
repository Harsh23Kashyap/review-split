"""Project sealed evidence; stringify exact fractions for safe browser transport."""
import hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
D=R/'site/data'
def web(x):
 if isinstance(x,dict):
  if set(x)=={'n','d','value'}:return {'n':str(x['n']),'d':str(x['d']),'value':x['value']}
  return {k:web(v) for k,v in x.items()}
 if isinstance(x,list):return [web(v) for v in x]
 return x
def encode(x):return (json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode()
def build():
 D.mkdir(exist_ok=True);(D/'cases').mkdir(exist_ok=True);rows=[];default=None
 for line in (R/'first-run/cases.jsonl').open():
  c=json.loads(line);body=encode(web(c));name='cases/'+c['id']+'.json';(D/name).write_bytes(body)
  rows.append(dict(id=c['id'],parameters=c['parameters'],primary=c['primary'],panel_error=None if c['mean_absolute_error']['panel_mean'] is None else c['mean_absolute_error']['panel_mean']['value'],calibrated_error=None if c['mean_absolute_error']['calibrated'] is None else c['mean_absolute_error']['calibrated']['value'],path=name,sha256=hashlib.sha256(body).hexdigest()))
  if default is None and c['primary'] and c['ranks']['panel_mean']==c['truth_rank'] and c['ranks']['calibrated']!=c['truth_rank']:default=c['id']
 index=dict(cases=rows,summary=web(json.loads((R/'first-run/summary.json').read_text())),analysis=web(json.loads((R/'ANALYSIS.json').read_text())),default_case=default,default_selection='Posthoc explanatory example of an additional false tie-break; not a prospective test selection.',source='https://www.netinst.org/Bondi_19-09.pdf',source_version='NET Working Paper19-09, September30,2019; distinct from unread2023/2025versions.',scope='Exact finite authored expectations; not sampled platform data or a field trial.')
 (D/'index.json').write_bytes(encode(index));print('Projected',len(rows),'cases; default',default)
if __name__=='__main__':build()
