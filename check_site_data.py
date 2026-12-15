"""Independent exact projection comparison, including safe fractional strings."""
import hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
index=json.loads((R/'site/data/index.json').read_text());assert len(index['cases'])==5670
ids=set()
def original(x):
 if isinstance(x,dict):
  if set(x)=={'n','d','value'}:
   assert isinstance(x['n'],str) and isinstance(x['d'],str)
   return {'n':int(x['n']),'d':int(x['d']),'value':x['value']}
  return {k:original(v) for k,v in x.items()}
 if isinstance(x,list):return [original(v) for v in x]
 return x
for line,row in zip((R/'first-run/cases.jsonl').open(),index['cases'],strict=True):
 c=json.loads(line);body=(R/'site/data'/row['path']).read_bytes();assert hashlib.sha256(body).hexdigest()==row['sha256'];assert original(json.loads(body))==c
 assert row['id']==c['id'] and row['parameters']==c['parameters'] and row['primary']==c['primary'];assert row['id'] not in ids;ids.add(row['id'])
 for name,field in [('panel_mean','panel_error'),('calibrated','calibrated_error')]:assert row[field]==(None if c['mean_absolute_error'][name] is None else c['mean_absolute_error'][name]['value'])
assert original(index['summary'])==json.loads((R/'first-run/summary.json').read_text())
assert original(index['analysis'])==json.loads((R/'ANALYSIS.json').read_text())
assert index['default_case'] in ids
print('PASS5670complete case projections, hashes, index fields, summary and analysis; exact fractional integers preserved as strings.')
