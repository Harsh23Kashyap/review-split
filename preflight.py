"""Invariant/source-anchor checks only; no primary census outcomes."""
import ast,hashlib,itertools,json,sys
from fractions import Fraction as F
from pathlib import Path
import run_study as runner
import check_study as checker
R=Path(__file__).resolve().parent
protocol=json.loads((R/'PROTOCOL.json').read_text());gate=json.loads((R/'sources/visual-reading.json').read_text());assert gate['complete'] and gate['paper_sha256']==protocol['source_pdf_sha256'];assert hashlib.sha256((R/'PROTOCOL.md').read_bytes()).hexdigest()==protocol['protocol_md_sha256']
assert not (R/'first-run').exists()
assert sum(1 for _ in runner.census())==5670
for dep in protocol['dependence']:
 types=runner.population(dep);assert len(types)==16 and sum(t[2] for t in types)==1
 assert sum(a*w for a,b,w in types)==sum(b*w for a,b,w in types)==0
 for d,s1,s2 in itertools.product(protocol['quality_gaps'],protocol['amplitudes'],protocol['amplitudes']):
  for a,b,w in types:assert 1<=3+F(d)/2+F(s1)*a<=5 and 1<=3-F(d)/2+F(s2)*b<=5
for mode in protocol['responses']:
 for r,z in itertools.product([F(1),F(2),F(5,2),F(3),F(4),F(5)],[False,True]):assert 0<=runner.response(mode,r,z)<=1
base=dict(gap='1/2',amplitude1='1/4',amplitude2='3/4',dependence='common',price_gap='0',response='complete',purchase='informed')
for mode in ['complete','stratum','silent','support_hole']:
 p={**base,'response':mode};case=runner.evaluate(p);checker.verify_case(case,p)
 if mode=='complete':
  assert case['scores']['panel_mean']==case['scores']['calibrated']==case['scores']['oracle_response']==case['scores']['population']
 if mode=='stratum':assert case['scores']['calibrated']==case['scores']['oracle_response']==case['scores']['population']
 if mode=='silent':assert case['scores']['panel_mean']==case['scores']['calibrated']==case['scores']['oracle_response']==[None,None] and case['intervals']==[[F(1),F(5)],[F(1),F(5)]]
 if mode=='support_hole':assert case['scores']['oracle_response'][0]==case['scores']['population'][0] and case['scores']['oracle_response'][1] is None
tree=ast.parse((R/'run_study.py').read_text());node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='calibrated');assert [a.arg for a in node.args.args]==['observed'];names={n.id for n in ast.walk(node) if isinstance(n,ast.Name)};assert names<={'observed','any','group','sum','g','F'}
# Historical source anchor: choice uses known FIT, not unobserved quality.
anchor=[[],[]]
for a,b in itertools.product([-1,1],[-2,2]):
 chosen=int(b>a);anchor[chosen].append(F(1+a) if chosen==0 else F(b))
means=[sum(values)/len(values) for values in anchor];variances=[sum((x-m)**2 for x in values)/len(values) for m,values in zip(means,anchor)];assert means==[1,2] and variances==[1,0]
report=dict(passed=True,phase='Invariant-only preflight before first scored census; no primary outcomes evaluated',source_gate_complete=True,census_count=5670,control_cases_checked=4,source_anchor_mean=[1,2],source_anchor_variance=[1,0],source_anchor_note='2019PDF prints1/4forfirstvariance; exact arithmetic of its specified shocks gives1. Version-specific caution, not currentjournalcorrection.',calibration_names=sorted(names),runner_sha256=hashlib.sha256((R/'run_study.py').read_bytes()).hexdigest(),checker_sha256=hashlib.sha256((R/'check_study.py').read_bytes()).hexdigest(),protocol_sha256=hashlib.sha256((R/'PROTOCOL.json').read_bytes()).hexdigest(),python=sys.version,device='CPU stdlib only; no model/MPS use')
(R/'FINAL_PREFLIGHT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
