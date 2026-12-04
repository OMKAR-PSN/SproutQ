# SproutQ

ABSTRACT: Surplus-food redistribution requires decisions about divisible quantities, indivisible batches and shared recipient resources. SproutQ evaluates these alternatives using a weather-informed urgency heuristic, a continuous linear program, a source-separable atomic baseline and a storage-capacity binary extension. The contribution is a transparent comparison of model assumptions and a verified small capacity-QUBO, rather than a new quantum optimization algorithm. Saved evaluations comprise 166 solver executions over 15 instances and 53 instance–weather–oracle cases, combining geographically grounded, semi-synthetic scenarios with constructed stress cases. In a constructed bottleneck, changing urgency alone reallocates 100 kg toward highly perishable food while increasing distance-weighted allocation by 2,989.36 kg km; the canonical four-by-four scenario shows no allocation change. A three-by-three capacity experiment uses nine assignment and four slack qubits. Exhaustive enumeration identifies 11 encoding-valid states among 8,192 states and 10 feasible allocation vectors among 512 possibilities. Its optimum utility is 33.680657, with 120 kg allocated, agreeing with the corresponding classical binary model. Five depth-one QAOA runs produce seven ground-state observations and 1,128 allocation-feasible observations in 50,000 shots. These findings distinguish encoding correctness from sampling performance. An earlier 15-qubit campaign uses a different, separable model and support-based extraction, and is reported separately. Weather scores are heuristic priorities, operational quantities are assumed, and simulator experiments do not establish field effectiveness or quantum advantage. The framework provides reproducible model comparisons and identifies feasibility, extraction and provenance requirements for future evaluation with operational donation records.

KEYWORDS: food redistribution; linear programming; quadratic optimization; QAOA; weather-informed allocation.

## Introduction

Food redistribution connects time-sensitive surplus with organizations that can receive it. A useful allocation must respect both the condition of the food and the recipient's available resources. Global food-waste measurement motivates intervention [1], but a dispatch model requires more specific information: batch quantities, remaining shelf life, category compatibility, storage and travel. An optimization score alone cannot establish that a proposed allocation was delivered or prevented waste.

Two modeling choices strongly affect this problem. A continuous flow model can divide a donation between recipients; an atomic model must send the whole batch to one recipient or leave it unassigned. Separately, a model without shared storage permits several individually attractive assignments to compete for the same unavailable capacity. These differences can dominate comparisons between classical and quantum solvers. The objective and feasible set therefore need to be stated before comparing returned values.

SproutQ examines three questions. First, when does a weather-informed urgency heuristic change allocation rather than merely change its numerical score? Second, how does storage coupling alter a whole-source baseline whose exact solution is otherwise trivial? Third, does an exactly verified capacity encoding yield useful feasible samples from shallow QAOA? We address these questions with saved paired classical evaluations and a small simulated quantum experiment.

The contributions are explicit continuous and atomic formulations, a storage-capacity QUBO with a bounded penalty argument, and an evaluation that distinguishes original utility, penalized energy and sampling events. The software architecture keeps the implemented baseline QAOA path separate from the capacity research module. The study applies existing optimization methods and does not propose a new QAOA algorithm.

## Related Work

Blackburn and Scudder study supply-chain strategies for perishable fresh produce and explain how the value of time affects handling decisions [2]. Their supply-chain setting differs from a single-epoch surplus allocation, but it motivates explicit attention to time sensitivity. Here weather adjusts a priority heuristic; it is not a validated deterioration or food-safety model. Thus the present comparisons cannot infer shelf-life extension from a larger allocation score.

Phillips, Hoenigman and Higbee model food rescue using empirical food-bank data and Monte Carlo simulation [3]. Their analysis ties recovery to donation dynamics, expiry and transport. It provides a useful contrast with the present deterministic snapshots: genuine operational records can inform the distribution of arrivals and losses, whereas geographic realism alone cannot. SproutQ isolates formulation and weather-policy effects on frozen inputs; it does not estimate the stochastic supply process or validate a rescue operation.

Linear and integer programming provide direct references for allocation models with divisible flows or binary choices. PuLP is a modeling interface for such problems [4], and CBC supplies a classical branch-and-cut solver [5]. In the uncoupled atomic case, even integer programming is unnecessary: each source independently selects its best positive eligible reward. This exact linear-time baseline is a stronger reference than treating exhaustive enumeration as the necessary classical competitor.

QAOA alternates cost and mixing evolution with classically optimized parameters [6]. Lucas describes Ising encodings of discrete optimization problems, including the use of penalties for constraints [7]. Zhou et al. investigate QAOA performance, mechanisms and parameter strategies [8]. These works motivate careful specification of penalties, initialization and optimization, but their results do not establish performance on this food-allocation instance. We evaluate feasible output events directly instead of interpreting a penalized-energy statistic as an allocation approximation ratio.

Meteorological provenance is a separate concern. Open-Meteo exposes historical weather and archived predictions [9], [10]; ERA5 combines observations and modeling in a global reanalysis [11]. A reanalysis provides a post-event reference, whereas a previous-run forecast represents earlier information. SproutQ preserves that distinction and combines weather with explicitly assumed operational quantities. Table I summarizes the formulation differences that determine which comparisons are meaningful.

TABLE1

## System and Allocation Models

### A. Architecture and eligibility

Figure 1 separates shared preprocessing from model-specific solution paths. Inputs describe food sources and recipient organizations. Eligibility excludes incompatible categories and explicitly expired food. Weather provenance accompanies the temperature, humidity, rainfall and wind inputs. Missing observations may produce explicitly labeled synthetic fallback weather in the application; such values are not observations or part of the frozen scientific weather archive.

FIG1

Let i denote a source and j a recipient. Supply sᵢ, demand dⱼ and storage bⱼ are in kilograms. E is the eligible-pair set; Dᵢⱼ is Haversine distance in kilometres, and pⱼ is an assumed priority score. Haversine distance does not model the road network. A source with specified remaining expiry eᵢ ≤ 0 is excluded. Missing expiry uses 24 h in the urgency calculation, an implementation default rather than a food-safety determination.

### B. Weather and urgency

The thermal/humidity multiplier S and transport-friction multiplier φ follow (1)–(2). T is temperature in degrees Celsius, H relative humidity in percent, R rainfall in mm/h and W wind in km/h. The clip operator limits its first argument to the given bounds; round₂ rounds to two decimal places. A and B are only auxiliary expressions used to fit the displayed equations.

EQ 1

EQ 2

Urgency is computed by (3). The category coefficient aᵢ is 1.00 for cooked meals, 0.85 for dairy, 0.50 for produce, 0.45 for bakery and 0.10 for canned goods; an unknown category uses 0.50. The denominator applies weather sensitivity to the effective remaining expiry. The lower bound 0.1 retains a nonzero priority for eligible food. These clipped linear heuristics are not an Arrhenius or Q10 implementation.

EQ 3

### C. Divisible continuous allocation

The LP chooses continuous quantities yᵢⱼ in kilograms to maximize (4), subject to (5). Ineligible pairs have no decision variable. Source totals cannot exceed supply; recipient totals cannot exceed either demand or storage. Each transfer is also bounded by 150 kg in the experiment. This is a per-edge bound, not a fleet-routing or vehicle-scheduling model.

EQ 4

EQ 5

The fixed coefficients reward allocated mass, urgency weighted by recipient priority, and short transport. They represent an illustrative scoring policy rather than fitted monetary or environmental values. The score is an arbitrary utility; mass and transport are reported separately. Because every decision is continuous, the correct formulation name is LP even if earlier software labels called it ILP.

### D. Atomic baseline and shared storage

For whole-source assignment, xᵢⱼ is binary and the reward gᵢⱼ is given by (6). The batch mass term is scaled by 100, while urgency is counted per selected batch. This objective is not the LP objective expressed in different notation. In particular, numerical scores from the two formulations cannot be treated as comparable kilograms or percentage gains.

EQ 6

EQ 7

With only (7), the baseline is separable. For each source, an exact scan selects the eligible recipient with the largest strictly positive reward, or chooses no assignment. The scan costs O(|E|). Negative rewards do not become positive through an absolute-value transformation. This baseline omits shared storage, demand and vehicle bounds, so several sources may collectively overload one recipient.

EQ 8

The capacity binary extension adds (8), which couples sources through recipient storage. It retains whole batches and source exclusivity. Demand and vehicle-transfer constraints remain absent from this branch; an allocation may exceed demand while satisfying its stated storage model. Independent validation must therefore distinguish a model violation from a constraint the model does not enforce.

## Capacity Encoding and Evaluation

### A. Exact mass units and penalties

The capacity-QUBO is a separate research implementation. Masses must be exactly representable in positive integer units qᵢ = sᵢ/Δ, with nonnegative integer capacities Cⱼ = bⱼ/Δ. Slack zⱼ represents every integer from zero to Cⱼ. The verified three-by-three instance uses Δ = 40 kg, capacities [2, 1, 1] units and slack weights [1, 1], [1], [1]. Nine assignment bits and four slack bits give 13 qubits. Duplicate unit weights allow more than one bit representation of some residual capacities.

EQ 9

Equation (9) minimizes negative original utility plus exclusivity and capacity penalties. Each exclusivity pair appears once. Under complete slack coverage, minimizing over slack leaves only overload residuals. Removing one assignment from an overloaded recipient reduces a positive integer squared residual by at least one and loses at most the largest positive edge reward. Removing a duplicate source assignment reduces its exclusivity penalty and cannot increase the minimized capacity penalty. Consequently, penalties greater than the largest positive reward allow strict energy-reducing repairs of violations under these assumptions.

This argument requires positive integer masses and complete residual coverage; it does not justify arbitrary rounding or incomplete binary slack. Here P₁ = P₂ = 27 exceeds the maximum absolute reward 21.287287. Enumeration independently verifies feasibility of the optimum. A saved diagnostic with P₁ = 20 and P₂ = 0.5 instead produces an infeasible minimum, illustrating why an unconstrained energy optimum is not automatically a valid allocation.

EQ 10

The Ising substitution (10) retains constant offset α when comparing polynomial and operator energies. Qiskit bitstrings reverse variable-index order; decoding reverses this convention before checking assignments and slack. Original utility is recomputed from x using (6). Penalized energy and decoded utility agree by a sign change only for a zero-penalty state under the corresponding minimization convention; a blanket absolute value is invalid.

### B. Data provenance and experimental scope

The saved suite contains 15 instances and 53 distinct instance–weather–oracle cases, evaluated in 166 solver executions. These are not 166 independent datasets. Ten geographically grounded weather scenarios comprise six Pune 4×4 cases, three Pune 12×16 tight-capacity cases and one Delaware 10×10 case. Two canonical cases and three fully synthetic stress cases complete the suite. Repeated policy evaluations reuse the same supplies, recipients and geography.

Pune coordinates are curated neighborhood or landmark centroids, not verified operating donor sites. Delaware recipient anchors come from the Food Bank of Delaware partner dataset, identifier drmh-cny3, published through the state open-data portal. Supplies, expiry, priorities, accepted categories, demands and storage are constructed operational assumptions. Unverified quarterly distribution-weight units were not used as donation quantities. The inspected public data did not provide synchronized batch-level donation, expiry and recipient-capacity records.

Weather inputs are frozen Open-Meteo archives with source and scenario manifests. Previous-day-one fields denote forecasts from approximately 24 h before valid time; ERA5 cases are explicitly post-event oracle cases. Forecast-versus-oracle comparisons are thus sensitivity checks, not evidence that future weather was available at dispatch. Frozen inputs and hashes support reproducibility without implying operational validation.

### C. Solver settings and measurement

Classical baselines include no-urgency and nominal-urgency LP, urgency-only weather LP, full-weather LP, greedy rules, source-wise exact binary and storage-constrained binary optimization. Urgency-only pairs hold geography, supply, demand, capacity, eligibility and transport friction fixed. Full-weather policies also change friction. Feasibility is checked after solving; allocation mass and distance-weighted mass provide interpretable outputs alongside utility.

The recorded Windows environment has 16 logical processors; the preserved evidence does not identify a CPU model or RAM capacity. Classical execution uses Python 3.13.7 and PuLP 3.3.2 with CBC. The isolated research environment uses Python 3.11.6, NumPy 1.26.4, SciPy 1.11.4, Qiskit 0.45.3 and Aer 0.13.3. These are research-environment versions, not versions inferred from a later integration smoke test.

Capacity QAOA begins in a uniform superposition and uses the encoded cost with an X mixer. Each seed initializes gamma and beta angles uniformly on [0, π] with NumPy's default generator. COBYLA minimizes exact statevector expected energy with at most 200 function evaluations. Final circuits execute 10,000 shots on AerSimulator with the corresponding simulator seed. Five depth-one runs use seeds 42–46; one depth-two run uses seed 42. The first depth-one entry is duplicated in the raw JSON and is counted only once.

Timing scopes differ. The classical wrapper includes edge weights, model construction, solving and validation. The quantum timer starts after QUBO/Ising preparation and includes parameter optimization and final sampling. Enumeration timing begins after construction. These measurements cannot support a direct end-to-end speedup ratio. The capacity records preserve rounded six-decimal angles, top states and scalar statistics, but not complete histograms or per-evaluation traces.

## Results

### A. Classical allocation and weather ablations

Table II reports paired urgency-only cases and a matched nominal three-by-three formulation comparison. The reported proxy sums allocated mass weighted by each source's urgency. Its coefficients change with weather, so a larger proxy alone does not demonstrate an improved allocation. In the canonical 4×4 case, both LP policies allocate 535 kg along the same edges, while the proxy rises from 454.17 to 492.51 solely because the coefficients change.

TABLE2

The constructed scarcity case allocates 100 kg under either policy, but shifts that mass from lower-priority food to highly perishable food. The assignment-matrix L1 change is 200 kg because it includes both removed and added flow. Transport rises from 68.96 to 3,058.32 kg km, a difference of 2,989.36 kg km. Figure 2 shows both the unchanged control and this prioritization–transport trade-off. The result is a controlled sensitivity example, not measured spoilage prevention.

FIG2

In the synthetic capacity case, fractional LP allocates 160 kg while capacity binary allocates 120 kg. The baseline whole-source policy overloads storage because it treats recipients independently. The capacity formulation removes overload but cannot split an 80-kg batch into 40-kg residual spaces. This illustrates a change in feasible plans rather than inferior optimization of the same model. Saved tight Pune and Delaware cases show the same qualitative issue: fractional and atomic decisions need separate feasible-set interpretations.

The larger scenarios reinforce the importance of matched policies. Under nominal weather, the tight Pune 12×16 LP allocates 1,325 kg compared with 570 kg for storage binary; Delaware 10×10 allocates 700 kg compared with 155 kg. Both capacity-binary outputs have zero storage overload. Within the LP alone, the urgency-only heatwave policy changes distance-weighted mass by −6.84 kg km in the tight Pune case and −534.66 kg km in Delaware, without changing total shipped mass. Thus weather-sensitive reallocation does not necessarily increase travel, and the constructed scarcity result is not a universal direction of effect.

A separate saved forecast–oracle evaluation applies a common realized-weather score to each policy. In the tight Pune monsoon pair, nominal, forecast-urgency and full-forecast policies yield the same allocation and realized objective of 27,089.7557. The oracle objective is 27,089.7773, only 0.0216 higher, despite an 80-kg L1 allocation difference. This comparison avoids mistaking changed urgency coefficients for policy gains and demonstrates that a visibly different plan may have almost identical weighted utility. It remains a retrospective, semi-synthetic check rather than an estimate of forecast value in practice.

### B. Capacity-QUBO verification and sampling

Enumeration covers all 8,192 full states. There are 11 valid allocation-and-slack states but only 10 feasible assignment vectors among 512 nine-bit possibilities. Slack degeneracy explains the unequal counts. The unique ground state has utility 33.680657 and allocates 120 kg, agreeing with CBC. Polynomial and Ising energies agree to 4.55 × 10⁻¹³ after including the constant offset.

The optimal assignment sends 40 kg from source 1 to recipient 2 and 80 kg from source 2 to recipient 1; source 3 is unassigned. In variable order its assignment bits are [0,1,0,1,0,0,0,0,0], with slack [0,0,0,1]. The reversed Qiskit display is 1000000001010. This explicit decoding verifies utility and feasibility without relying on a solver's objective label.

TABLE3

Table III reports all six executions and their finite-shot counts. Across depth-one runs, 1,128/50,000 shots are allocation-feasible (2.256%), 80/50,000 satisfy both allocation and slack (0.160%), and 7/50,000 are ground states (0.014%). There are 89 optimal-assignment observations regardless of slack, a different event again. Thus selecting a high-utility assignment after ignoring or repairing slack must not be reported as a ground-state sample.

FIG3

Figure 3 separates the five depth-one seeds from the exploratory depth-two run and exposes rare ground-state counts on their own scale. The depth-two run records 698 allocation-feasible and 78 encoding-feasible shots but no ground-state shot. Its saved exact ground-state probability is nonzero (approximately 0.000109). Zero observations in 10,000 shots therefore do not establish zero probability. One run cannot establish a reliable depth trend, and the two budget-limited depth-one runs further qualify comparisons of optimizer outcomes.

### C. Historical separable campaign

The earlier 15-qubit experiment concerns a different, separable baseline. It used depth two, COBYLA with budget 100, and exact Sampler probabilities without finite-shot noise. One NumPy generator seeded 42 drew four initial angles uniformly on [0, π]; algorithm seeds spanned 0–19. Extraction searched represented feasible candidates with probability at least 10⁻⁶ and selected by objective value. An extracted optimum hit is therefore not the probability of sampling an optimum.

Recalculation from the 20 original saved runs gives utility 100.6495 ± 0.5830 (sample standard deviation), 13/20 extracted optimum hits within 0.001, and mean gap 0.3219% with median zero. Mean wall time is 927.81 s and median 157.94 s. Excluding anomalous run 11 changes the mean to 154.35 s; this sensitivity statistic does not replace the full mean. Later distribution reconstruction reran optimization rather than simply replaying original final angles. These provenance and extraction differences preclude pooling the historical values with the 13-qubit capacity results.

## Discussion and Limitations

Weather-informed urgency is useful as an explicit planning preference when scarcity forces a choice between eligible donations. The no-effect control shows why changed scores must be accompanied by changed allocation vectors. The scarcity example also shows the price of that preference in transport. Before operational adoption, organizations would need to determine whether the travel burden and handling requirements justify prioritizing the chosen food, using calibrated shelf-life information and actual dispatch records.

Shared storage is a substantive modeling requirement even when every source-wise decision is individually attractive. It converts independent choices into a coupled allocation problem. Classical capacity optimization is therefore an essential reference, and preserving the simpler baseline helps identify overload caused by omitted constraints. The mass difference between continuous and atomic models reflects both granularity and different objectives; it cannot be assigned entirely to a solver's quality.

A verified QUBO establishes that its global minimum represents the intended feasible optimum. It does not establish that shallow QAOA prepares that state with useful frequency. Here the feasible encoding occupies a small fraction of the full space, and an ordinary X mixer does not preserve the constraints. Evaluating allocation feasibility separately reveals how often slack alone causes a rejection. Feasibility-preserving encodings, alternative mixers or additional optimizer budgets would require new matched experiments before any performance conclusion.

Operational quantities remain assumed, distances omit roads and vehicle scheduling, and the weather proxy is uncalibrated. The binary capacity branch omits demand and transfer limits. Quantum results concern one small synthetic capacity instance on a noiseless simulator; the saved summaries limit exact replay. Local browser and one-qubit smoke checks establish integration behavior only. They do not validate delivery operations and are excluded from the scientific tables. The capacity-QUBO remains separate from the application's baseline QAOA path.

A useful operational evaluation would log the decision-time forecast, its issue and valid times, the actual recipient headroom, and the accepted or rejected dispatch. Follow-up records would need to distinguish offered mass, collected mass, delivered mass and consumed food before estimating avoided waste. A common realized-weather scoring rule could then compare policies without granting the forecast policy hindsight. These requirements follow from the present provenance gaps and are not measurements made in this study.

The same separation applies to future computational comparisons. A fair capacity benchmark would hold the instance, reward coefficients and feasibility rules fixed; include model construction and validation in an end-to-end timing scope; and retain full distributions and unrounded optimized parameters. Reporting optimizer termination, shot counts and feasible utility jointly would make failures visible rather than replacing them with the best supported candidate. Such a protocol would test whether changes improve usable allocations, not merely an energy surrogate.

## Conclusion

SproutQ demonstrates how weather priorities, batch granularity and shared storage change the meaning of an allocation comparison. Paired classical results include both an unchanged allocation and a constructed prioritization–transport trade-off. Exact enumeration verifies a small capacity encoding, while repeated depth-one sampling shows that encoding correctness does not ensure frequent feasible or optimal outputs. The appropriate next evidence is matched operational donation data and broader controlled capacity experiments. The present results support transparent model selection and reproducible evaluation, not measured waste reduction or quantum advantage.

## REFERENCES

[1] United Nations Environment Programme, Food Waste Index Report 2024. Nairobi, Kenya: UNEP, 2024.

[2] J. Blackburn and G. Scudder, “Supply chain strategies for perishable products: The case of fresh produce,” Production and Operations Management, vol. 18, no. 2, pp. 129–137, 2009, doi: 10.1111/j.1937-5956.2009.01016.x.

[3] C. Phillips, R. Hoenigman, and B. Higbee, “Food redistribution as optimization,” University of Colorado, Tech. Rep. CU-CS-1085-11, arXiv:1108.5768, 2011.

[4] COIN-OR PuLP documentation team, “Optimization with PuLP.” Accessed: Nov. 12, 2026. [Online]. Available: https://coin-or.github.io/pulp/

[5] COIN-OR, “Cbc: COIN-OR Branch-and-Cut solver.” Accessed: Nov. 12, 2026. [Online]. Available: https://github.com/coin-or/Cbc

[6] E. Farhi, J. Goldstone, and S. Gutmann, “A quantum approximate optimization algorithm,” arXiv:1411.4028, 2014.

[7] A. Lucas, “Ising formulations of many NP problems,” Frontiers in Physics, vol. 2, art. 5, 2014, doi: 10.3389/fphy.2014.00005.

[8] L. Zhou, S.-T. Wang, S. Choi, H. Pichler, and M. D. Lukin, “Quantum approximate optimization algorithm: Performance, mechanism, and implementation on near-term devices,” Physical Review X, vol. 10, art. 021067, 2020, doi: 10.1103/PhysRevX.10.021067.

[9] Open-Meteo, “Historical weather API.” Accessed: Nov. 12, 2026. [Online]. Available: https://open-meteo.com/en/docs/historical-weather-api

[10] Open-Meteo, “Previous runs API.” Accessed: Nov. 12, 2026. [Online]. Available: https://open-meteo.com/en/docs/previous-runs-api

[11] H. Hersbach et al., “The ERA5 global reanalysis,” Quarterly Journal of the Royal Meteorological Society, vol. 146, no. 730, pp. 1999–2049, 2020, doi: 10.1002/qj.3803.
