import json,csv,hashlib
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).parent
for d in ['figures','tables']: (R/d).mkdir(exist_ok=True)
q=json.loads(Path('sanket_2026/results/03_qubo_verification.json').read_text())
b=json.loads(Path('sanket_2026/results/02_classical_baselines.json').read_text())
runs=q['qaoa']['p1_multiseed']; rows=[]
for r in runs+[q['qaoa']['p2_seed42']]:
 row={k:r[k] for k in ['p_layers','seed','shots','runtime_sec','optimizer_evals']}
 for k in ['ground_state_probability_shots','x_feasible_probability_shots','feasible_subspace_probability_shots','optimal_x_probability_shots']:row[k]=r[k];row[k+'_count']=round(r[k]*r['shots'])
 rows.append(row)
with (R/'tables/capacity_qaoa.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
summary={'executions':len(b['results']),'instances':len(set(x['instance'] for x in b['results'])),'cases':len(set((x['instance'],x['weather_condition'],x['is_oracle']) for x in b['results'])),'p1_shots':sum(r['shots'] for r in rows[:5]),'p1_ground_counts':sum(r['ground_state_probability_shots_count'] for r in rows[:5]),'p1_allocation_feasible_counts':sum(r['x_feasible_probability_shots_count'] for r in rows[:5]),'ground_utility':q['enumeration']['ground_state_original_utility']}
(R/'recalculated_statistics.json').write_text(json.dumps(summary,indent=2))
plt.rcParams.update({'font.size':7,'font.family':'DejaVu Sans'})
fig,ax=plt.subplots(figsize=(3.3,2.8));xs=list(range(6))
for key,label,marker in [('x_feasible_probability_shots','Allocation feasible','o'),('feasible_subspace_probability_shots','Encoding feasible','s'),('ground_state_probability_shots','Ground state','^')]: ax.plot(xs,[r[key]*100 for r in rows],marker=marker,label=label)
ax.set_xticks(xs,['p1/42','p1/43','p1/44','p1/45','p1/46','p2/42']);ax.set_ylabel('Measured frequency (%)');ax.set_xlabel('Depth / seed (p2: exploratory single run)');ax.legend(fontsize=6);fig.tight_layout()
for ext in ['svg','pdf','png']:fig.savefig(R/f'figures/capacity_sampling.{ext}',dpi=300)
selected=[c for c in b['baseline_comparisons'] if c['comparison_type']=='heatwave_forecast_urgency_only_transit_fixed_1.0' and c['instance'] in ['instance_4x4','instance_bottleneck']]
with (R/'tables/weather_pairs.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=selected[0]);w.writeheader();w.writerows(selected)
fig,axes=plt.subplots(1,2,figsize=(3.3,2.8));labels=['Canonical' if c['instance']=='instance_4x4' else 'Bottleneck' for c in selected]
axes[0].bar(labels,[c['delta_high_perishable_kg'] for c in selected],color='0.3');axes[0].set_ylabel('Change in perishable allocation (kg)')
axes[1].bar(labels,[c['delta_distance_weighted_allocation_km_kg'] for c in selected],color='0.6');axes[1].set_ylabel('Change in transport (kg km)');fig.tight_layout()
for ext in ['svg','pdf','png']:fig.savefig(R/f'figures/weather_pairs.{ext}',dpi=300)
print(summary)
