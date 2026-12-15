"""Require byte-identical exact scientific outputs for a complete fresh run."""
import hashlib,json,sys
from pathlib import Path
R=Path(__file__).resolve().parent
folder=R/sys.argv[1];files=['cases.jsonl','summary.json','terminal.json','independent-validation.json'];rows=[]
for name in files:
 a=(R/'first-run'/name).read_bytes();b=(folder/name).read_bytes();assert a==b,name
 rows.append(dict(file=name,byte_equal=True,sha256=hashlib.sha256(a).hexdigest()))
report=dict(passed=True,files=rows,scope='Exact rational scientific outputs; started-head and runtime metadata intentionally excluded.')
(folder/'comparison.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
