"""Exact expectation-level review selection census. Run only after preflight."""
import argparse,hashlib,itertools,json,subprocess,time,traceback
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parent
LEVELS=[F(-1),F(-1,2),F(1,2),F(1)]
MASS=[F(1,8),F(3,8),F(3,8),F(1,8)]
METHODS=['buyer_mean','voluntary_mean','panel_mean','calibrated','oracle_response','population']

def pack(x):
 if isinstance(x,F):return {'n':x.numerator,'d':x.denominator,'value':float(x)}
 if isinstance(x,dict):return {k:pack(v) for k,v in x.items()}
 if isinstance(x,(list,tuple)):return [pack(v) for v in x]
 return x

def dump(path,x):path.write_text(json.dumps(pack(x),sort_keys=True,separators=(',',':'))+'\n')
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def rank(a,b):return None if a is None or b is None else (a>b)-(a<b)
def mean(n,d):return n/d if d else None

def calibrated(observed):
 # Observation-only API: no latent rating, quality, type or propensity argument.
 if any(group['response_mass']==0 for group in observed):return None
 return sum((g['invitation_mass']*g['star_sum']/g['response_mass'] for g in observed),F(0))

def response(mode,r,z):
 if mode=='complete':return F(1)
 if mode=='stratum':return F(3,4) if z else F(1,4)
 if mode=='extremity':return F(3,4) if r<=2 or r>=4 else F(1,4)
 if mode=='positive':return F(1,4)+(r-1)/8
 if mode=='negative':return F(3,4)-(r-1)/8
 if mode=='support_hole':return F(3,4) if r>=3 else F(0)
 if mode=='silent':return F(0)
 raise ValueError(mode)

def population(dependence):
 rows=[]
 for i,a in enumerate(LEVELS):
  for j,b in enumerate(LEVELS):
   independent=MASS[i]*MASS[j]
   weight=independent if dependence=='independent' else (independent+(MASS[i] if b==(a if dependence=='common' else -a) else 0))/2
   rows.append((a,b,weight))
 return rows

def census():
 p=json.loads((ROOT/'PROTOCOL.json').read_text())
 for d,s1,s2,dep,g,mode,choice in itertools.product(p['quality_gaps'],p['amplitudes'],p['amplitudes'],p['dependence'],p['price_gaps'],p['responses'],p['purchase_regimes']):
  yield dict(gap=d,amplitude1=s1,amplitude2=s2,dependence=dep,price_gap=g,response=mode,purchase=choice)

def identifier(p):return '_'.join(str(p[k]).replace('/','of') for k in ['gap','amplitude1','amplitude2','dependence','price_gap','response','purchase'])

def evaluate(p):
 d,s1,s2,g=map(F,[p['gap'],p['amplitude1'],p['amplitude2'],p['price_gap']]);q=[3+d/2,3-d/2];prices=[1+g/2,1-g/2]
 rows=[]
 for a,b,w in population(p['dependence']):
  r=[q[0]+s1*a,q[1]+s2*b];assert all(1<=x<=5 for x in r)
  u=[r[i]-prices[i] for i in range(2)]
  take=[F(1,2),F(1,2)] if p['purchase']=='random' or u[0]==u[1] else [F(u[0]>u[1]),F(u[1]>u[0])]
  z=a>0;prob=[response(p['response'],x,z) for x in r]
  rows.append(dict(a=a,b=b,weight=w,stratum='positive' if z else 'negative',stars=r,purchase_probability=take,response_probability=prob))
 scores={m:[] for m in METHODS};intervals=[];observations=[]
 for i in range(2):
  buyers=sum((t['weight']*t['purchase_probability'][i] for t in rows),F(0));buyer_sum=sum((t['weight']*t['purchase_probability'][i]*t['stars'][i] for t in rows),F(0))
  volunteers=sum((t['weight']*t['purchase_probability'][i]*t['response_probability'][i] for t in rows),F(0));volunteer_sum=sum((t['weight']*t['purchase_probability'][i]*t['response_probability'][i]*t['stars'][i] for t in rows),F(0))
  groups=[]
  for z in ['negative','positive']:
   types=[t for t in rows if t['stratum']==z]
   groups.append(dict(stratum=z,invitation_mass=sum((t['weight'] for t in types),F(0)),response_mass=sum((t['weight']*t['response_probability'][i] for t in types),F(0)),star_sum=sum((t['weight']*t['response_probability'][i]*t['stars'][i] for t in types),F(0))))
  m=sum((t['response_mass'] for t in groups),F(0));total=sum((t['star_sum'] for t in groups),F(0));lo=total+1-m;hi=total+5*(1-m)
  oracle=all(t['response_probability'][i]>0 for t in rows)
  oracle_n=sum((t['weight']*t['response_probability'][i]*t['stars'][i]/t['response_probability'][i] for t in rows),F(0)) if oracle else None
  scores['buyer_mean'].append(mean(buyer_sum,buyers));scores['voluntary_mean'].append(mean(volunteer_sum,volunteers));scores['panel_mean'].append(mean(total,m));scores['calibrated'].append(calibrated(groups));scores['oracle_response'].append(oracle_n);scores['population'].append(sum((t['weight']*t['stars'][i] for t in rows),F(0)))
  intervals.append([lo,hi]);observations.append(dict(strata=groups,response_mass=m,star_sum=total,buyer_mass=buyers,buyer_star_sum=buyer_sum,voluntary_mass=volunteers,voluntary_star_sum=volunteer_sum))
 truth=rank(*scores['population']);ranks={m:rank(*v) for m,v in scores.items()};bounds_rank=1 if intervals[0][0]>intervals[1][1] else -1 if intervals[1][0]>intervals[0][1] else 0 if intervals[0][0]==intervals[0][1]==intervals[1][0]==intervals[1][1] else None
 errors={m:None if any(x is None for x in v) else sum((abs(v[i]-scores['population'][i]) for i in range(2)),F(0))/2 for m,v in scores.items()}
 primary=p['purchase']=='informed' and p['response'] in ['extremity','positive','negative']
 return dict(id=identifier(p),parameters=p,types=rows,observations=observations,scores=scores,intervals=intervals,ranks=ranks,bounds_rank=bounds_rank,truth_rank=truth,mean_absolute_error=errors,primary=primary,primary_difference=errors['calibrated']-errors['panel_mean'] if primary else None)

def summarize(cases):
 primary=[c for c in cases if c['primary']];diff=[c['primary_difference'] for c in primary]
 def endpoint(rows):
  values=[c['primary_difference'] for c in rows]
  return dict(cases=len(values),mean_difference=sum(values,F(0))/len(values),lower=sum(x<0 for x in values),ties=sum(x==0 for x in values),higher=sum(x>0 for x in values))
 metrics={}
 for name in METHODS+['bounds']:
  decisions=[(c['bounds_rank'] if name=='bounds' else c['ranks'][name],c['truth_rank']) for c in cases]
  decided=[(a,b) for a,b in decisions if a is not None]
  metrics[name]=dict(total=len(cases),decisions=len(decided),abstentions=len(cases)-len(decided),wrong=sum(a!=b for a,b in decided))
 return dict(complete_cases=len(cases),primary=endpoint(primary),by_response={m:endpoint([c for c in primary if c['parameters']['response']==m]) for m in ['extremity','positive','negative']},by_dependence={m:endpoint([c for c in primary if c['parameters']['dependence']==m]) for m in ['independent','common','opposed']},decision_metrics=metrics,scope='Exact finite authored expectations, not a sampled audit, empirical replication or universal improvement.')

def main():
 parser=argparse.ArgumentParser();parser.add_argument('output');args=parser.parse_args();p=json.loads((ROOT/'PROTOCOL.json').read_text());gate=json.loads((ROOT/'sources/visual-reading.json').read_text());assert gate['complete'] and gate['paper_sha256']==p['source_pdf_sha256'];assert sha(ROOT/'PROTOCOL.md')==p['protocol_md_sha256'];assert json.loads((ROOT/'FINAL_PREFLIGHT.json').read_text())['passed']
 out=ROOT/args.output;out.mkdir(exist_ok=False);dump(out/'started.json',dict(head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),protocol_sha256=sha(ROOT/'PROTOCOL.json'),runner_sha256=sha(Path(__file__)),state='running'));began=time.monotonic()
 try:
  cases=[]
  with (out/'cases.jsonl').open('w') as stream:
   for n,parameters in enumerate(census(),1):
    case=evaluate(parameters);cases.append(case);stream.write(json.dumps(pack(case),sort_keys=True,separators=(',',':'))+'\n')
    if n%270==0:print(json.dumps({'complete_cases':n,'total':5670}),flush=True)
  assert len(cases)==p['cases'];dump(out/'summary.json',summarize(cases));dump(out/'terminal.json',dict(complete=True,cases=len(cases),output_hashes={f:sha(out/f) for f in ['cases.jsonl','summary.json']}));dump(out/'timing.json',dict(elapsed_seconds=time.monotonic()-began))
 except Exception:
  (out/'FIRST_FAILURE.txt').write_text(traceback.format_exc());raise
if __name__=='__main__':main()
