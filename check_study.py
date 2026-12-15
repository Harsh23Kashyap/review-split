"""Independent scalar validation; does not import the census runner."""
import hashlib,itertools,json,sys
from fractions import Fraction
from pathlib import Path
R=Path(__file__).resolve().parent
Q=Fraction
NAMES=['buyer_mean','voluntary_mean','panel_mean','calibrated','oracle_response','population']

def read_value(x):
 if isinstance(x,dict):
  if set(x)=={'n','d','value'}:
   assert type(x['n']) is int and type(x['d']) is int and x['d']>0
   q=Q(x['n'],x['d']);assert q.numerator==x['n'] and q.denominator==x['d'] and float(q)==x['value'];return q
  return {k:read_value(v) for k,v in x.items()}
 if isinstance(x,list):return [read_value(v) for v in x]
 return x

def output(x):
 if isinstance(x,Q):return {'n':x.numerator,'d':x.denominator,'value':float(x)}
 if isinstance(x,dict):return {k:output(v) for k,v in x.items()}
 if isinstance(x,list):return [output(v) for v in x]
 return x

def ordered_parameters(protocol):
 names=['gap','amplitude1','amplitude2','dependence','price_gap','response','purchase']
 sets=[protocol['quality_gaps'],protocol['amplitudes'],protocol['amplitudes'],protocol['dependence'],protocol['price_gaps'],protocol['responses'],protocol['purchase_regimes']]
 for values in itertools.product(*sets):yield dict(zip(names,values))

def verify_case(c,p):
 assert c['parameters']==p
 assert c['id']=='_'.join(v.replace('/','of') for v in p.values())
 levels=[Q(-1),Q(-1,2),Q(1,2),Q(1)];weights=[1,3,3,1]
 pair_weights=[];ratings=[];purchase=[];responses=[];strata=[]
 for aidx in range(4):
  for bidx in range(4):
   a,b=levels[aidx],levels[bidx];weight=Q(weights[aidx]*weights[bidx],64)
   if p['dependence']!='independent':
    matched=(aidx==bidx) if p['dependence']=='common' else (aidx+bidx==3)
    weight=(weight+(Q(weights[aidx],8) if matched else Q(0)))/2
   r=[Q(3)+Q(p['gap'])/2+Q(p['amplitude1'])*a,Q(3)-Q(p['gap'])/2+Q(p['amplitude2'])*b]
   utility_gap=r[0]-r[1]-Q(p['price_gap'])
   take=[Q(1,2),Q(1,2)] if p['purchase']=='random' or utility_gap==0 else [Q(int(utility_gap>0)),Q(int(utility_gap<0))]
   pr=[]
   for rating in r:
    mode=p['response']
    probability={'complete':lambda:Q(1),'stratum':lambda:Q(3 if a>0 else 1,4),'extremity':lambda:Q(3 if rating<=2 or rating>=4 else 1,4),'positive':lambda:(rating+1)/8,'negative':lambda:(7-rating)/8,'support_hole':lambda:Q(3,4) if rating>=3 else Q(0),'silent':lambda:Q(0)}[mode]()
    assert 0<=probability<=1 and 1<=rating<=5;pr.append(probability)
   typ=dict(a=a,b=b,weight=weight,stratum='positive' if a>0 else 'negative',stars=r,purchase_probability=take,response_probability=pr)
   assert c['types'][len(pair_weights)]==typ
   pair_weights.append(weight);ratings.append(r);purchase.append(take);responses.append(pr);strata.append(a>0)
 assert len(c['types'])==16 and sum(pair_weights)==1
 assert sum(w*levels[i//4] for i,w in enumerate(pair_weights))==0
 assert sum(w*levels[i%4] for i,w in enumerate(pair_weights))==0
 expected_scores={m:[] for m in NAMES};bounds=[]
 for product in range(2):
  bm=bs=vm=vs=pm=ps=truth=oracle=Q(0);valid=True;group_mass=[Q(0),Q(0)];group_response=[Q(0),Q(0)];group_sum=[Q(0),Q(0)]
  for t,w in enumerate(pair_weights):
   r=ratings[t][product];b=purchase[t][product];resp=responses[t][product];z=int(strata[t]);bm+=w*b;bs+=w*b*r;vm+=w*b*resp;vs+=w*b*resp*r;pm+=w*resp;ps+=w*resp*r;truth+=w*r;group_mass[z]+=w;group_response[z]+=w*resp;group_sum[z]+=w*resp*r
   if resp==0:valid=False
   else:oracle+=w*resp*r/resp
  groups=[dict(stratum='positive' if z else 'negative',invitation_mass=group_mass[z],response_mass=group_response[z],star_sum=group_sum[z]) for z in range(2)]
  observation=dict(strata=groups,response_mass=pm,star_sum=ps,buyer_mass=bm,buyer_star_sum=bs,voluntary_mass=vm,voluntary_star_sum=vs)
  assert c['observations'][product]==observation
  vals=[bs/bm if bm else None,vs/vm if vm else None,ps/pm if pm else None,sum(group_mass[z]*group_sum[z]/group_response[z] for z in range(2)) if all(group_response) else None,oracle if valid else None,truth]
  for name,val in zip(NAMES,vals):expected_scores[name].append(val)
  interval=[ps+1-pm,ps+5-5*pm];assert interval[0]<=truth<=interval[1];bounds.append(interval)
  assert truth==3+(Q(p['gap'])/2 if product==0 else -Q(p['gap'])/2)
 assert c['scores']==expected_scores and c['intervals']==bounds
 sign=lambda a,b:None if a is None or b is None else int(a>b)-int(a<b)
 ranks={m:sign(*v) for m,v in expected_scores.items()};truth_rank=sign(*expected_scores['population']);assert c['ranks']==ranks and c['truth_rank']==truth_rank
 bound_rank=None
 if bounds[0][0]>bounds[1][1]:bound_rank=1
 elif bounds[1][0]>bounds[0][1]:bound_rank=-1
 elif bounds[0][0]==bounds[0][1] and bounds[1][0]==bounds[1][1] and bounds[0][0]==bounds[1][0]:bound_rank=0
 assert c['bounds_rank']==bound_rank
 if bound_rank is not None:assert bound_rank==truth_rank
 errors={m:None if None in v else (abs(v[0]-expected_scores['population'][0])+abs(v[1]-expected_scores['population'][1]))/2 for m,v in expected_scores.items()};assert c['mean_absolute_error']==errors
 primary=p['purchase']=='informed' and p['response'] in ['extremity','positive','negative'];assert c['primary']==primary
 assert c['primary_difference']==(errors['calibrated']-errors['panel_mean'] if primary else None)
 return c

def main():
 folder=R/sys.argv[1];protocol=json.loads((R/'PROTOCOL.json').read_text());assert hashlib.sha256((R/'PROTOCOL.md').read_bytes()).hexdigest()==protocol['protocol_md_sha256']
 rows=[]
 with (folder/'cases.jsonl').open() as stream:
  for n,p in enumerate(ordered_parameters(protocol),1):
   line=stream.readline();assert line;rows.append(verify_case(read_value(json.loads(line)),p))
   if n%270==0:print(json.dumps({'checked_cases':n,'total':5670}),flush=True)
  assert stream.read()==''
 assert len(rows)==5670 and len({c['id'] for c in rows})==5670
 primary=[c for c in rows if c['primary']];assert len(primary)==1215
 def aggregate(cases):
  diffs=[c['primary_difference'] for c in cases]
  return dict(cases=len(diffs),mean_difference=sum(diffs,Q(0))/len(diffs),lower=sum(x<0 for x in diffs),ties=sum(x==0 for x in diffs),higher=sum(x>0 for x in diffs))
 metrics={}
 for m in NAMES+['bounds']:
  decisions=[c['bounds_rank'] if m=='bounds' else c['ranks'][m] for c in rows];nonnull=sum(v is not None for v in decisions)
  metrics[m]=dict(total=len(rows),decisions=nonnull,abstentions=len(rows)-nonnull,wrong=sum(v is not None and v!=c['truth_rank'] for c,v in zip(rows,decisions)))
 expected=dict(complete_cases=5670,primary=aggregate(primary),by_response={m:aggregate([c for c in primary if c['parameters']['response']==m]) for m in ['extremity','positive','negative']},by_dependence={m:aggregate([c for c in primary if c['parameters']['dependence']==m]) for m in ['independent','common','opposed']},decision_metrics=metrics,scope='Exact finite authored expectations, not a sampled audit, empirical replication or universal improvement.')
 assert read_value(json.loads((folder/'summary.json').read_text()))==expected
 terminal=json.loads((folder/'terminal.json').read_text());assert terminal['complete'] and terminal['cases']==5670
 for name,digest in terminal['output_hashes'].items():assert hashlib.sha256((folder/name).read_bytes()).hexdigest()==digest
 report=dict(passed=True,cases=5670,primary_cases=1215,types_per_case=16,products=2,arithmetic='Independent exact fractions; all row contributions, scores, intervals, decisions and summaries checked.',scope='Same finite authored model; no external or empirical validation.')
 (folder/'independent-validation.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report))
if __name__=='__main__':main()
