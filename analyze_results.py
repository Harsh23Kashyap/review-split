"""Post-run descriptive analysis; never modifies frozen evidence."""
import json
from fractions import Fraction as F
from pathlib import Path
from check_study import read_value,output
R=Path(__file__).resolve().parent
rows=[read_value(json.loads(line)) for line in (R/'first-run/cases.jsonl').open()];primary=[c for c in rows if c['primary']]
report={'scope':'Post-run descriptive analysis; no protocol, implementation or outputs changed.'}
report['primary_mean_error']={m:sum(c['mean_absolute_error'][m] for c in primary)/len(primary) for m in ['panel_mean','calibrated']}
report['primary_nonzero_calibrated_error']=sum(c['mean_absolute_error']['calibrated']!=0 for c in primary)
report['distinct_primary_panel_worlds']=len({tuple(c['parameters'][k] for k in ['gap','amplitude1','amplitude2','dependence','response']) for c in primary})
report['price_duplicate_note']='Primary panel estimates do not use prices:405distinct panel worlds repeated over3price gaps. All1215prespecified rows remain; no independent-observation or population-CI claim.'
report['bounds_decisions_by_response']={m:sum(c['bounds_rank'] is not None for c in rows if c['parameters']['response']==m) for m in ['complete','stratum','extremity','positive','negative','support_hole','silent']}
report['primary_wrong_ranks']={m:sum(c['ranks'][m]!=c['truth_rank'] for c in primary) for m in ['panel_mean','calibrated']}
report['primary_wrong_rank_breakdown']={m:{group:sum(c['ranks'][m]!=c['truth_rank'] for c in primary if (c['truth_rank']==0)==(group=='true_ties')) for group in ['true_ties','strict_truth']} for m in ['panel_mean','calibrated']}
report['primary_paired_rank_changes']={label:sum(test(c) for c in primary) for label,test in {'fixes':lambda c:c['ranks']['calibrated']==c['truth_rank'] and c['ranks']['panel_mean']!=c['truth_rank'],'losses':lambda c:c['ranks']['calibrated']!=c['truth_rank'] and c['ranks']['panel_mean']==c['truth_rank']}.items()}
report['posthoc_explanatory_case']=next(c['id'] for c in primary if c['mean_absolute_error']['calibrated']>0 and c['primary_difference']<0 and c['truth_rank']!=0)
(R/'ANALYSIS.json').write_text(json.dumps(output(report),indent=2)+'\n');print(json.dumps(output(report),indent=2))
