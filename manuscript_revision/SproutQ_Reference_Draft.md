# SproutQ: Weather-Aware Surplus Food Redistribution Using Continuous Allocation and Binary Quadratic Optimization

## Abstract
Surplus-food redistribution requires decisions about divisible quantities, indivisible batches and shared recipient resources. SproutQ evaluates these alternatives using a weather-informed urgency heuristic, a continuous linear program, a source-separable atomic baseline and a storage-capacity binary extension. The contribution is a transparent comparison of model assumptions and a verified small capacity-QUBO, rather than a new quantum optimization algorithm. Saved evaluations comprise 166 solver executions over 15 instances and 53 instance–weather–oracle cases, combining geographically grounded, semi-synthetic scenarios with constructed stress cases. In a constructed bottleneck, changing urgency alone reallocates 100 kg toward highly perishable food while increasing distance-weighted allocation by 2,989.36 kg km; the canonical four-by-four scenario shows no allocation change. A three-by-three capacity experiment uses nine assignment and four slack qubits. Exhaustive enumeration identifies 11 encoding-valid states among 8,192 states and 10 feasible allocation vectors among 512 possibilities. Its optimum utility is 33.680657, with 120 kg allocated, agreeing with the corresponding classical binary model. Five depth-one QAOA runs produce seven ground-state observations and 1,128 allocation-feasible observations in 50,000 shots. These findings distinguish encoding correctness from sampling performance. An earlier 15-qubit campaign uses a different, separable model and support-based extraction, and is reported separately. Weather scores are heuristic priorities, operational quantities are assumed, and simulator experiments do not establish field effectiveness or quantum advantage. The framework provides reproducible model comparisons and identifies feasibility, extraction and provenance requirements for future evaluation with operational donation records.

Keywords—food redistribution; linear programming; quadratic optimization; QAOA; weather-informed allocation.

## I. Introduction
Food allocation decisions depend on what may be divided and which resources are shared. A kilogram-flow model can split a source among recipients; an atomic model cannot. Consequently, their utilities and feasible sets must be compared within each formulation. SproutQ makes this distinction explicit and evaluates whether weather-informed priorities change planned allocations under resource scarcity.

The central contribution is an evidence-based formulation comparison: continuous allocation, a source-wise exact baseline, a capacity-coupled binary model, and an independently verified capacity-QUBO. Quantum approximate optimization [1] is used as an existing variational method. The study neither introduces a new QAOA algorithm nor establishes computational advantage. A correct Hamiltonian encoding is necessary but does not imply that a shallow variational circuit returns useful feasible allocations with high probability.

## II. Related Work
QAOA alternates cost and mixing evolution under classical parameter optimization [1]. Ising formulations express discrete objectives and constraints through energy penalties [2]. These foundations motivate the implementation, but do not establish performance for food allocation. Classical LP and binary integer optimization remain appropriate references for the corresponding feasible sets. The present study focuses on constraint and extraction semantics rather than a new circuit family. Domain-specific comparison and independent operational calibration remain necessary to establish practical benefit.

## III. Allocation Models and Weather Inputs
Let i index food sources and j recipient organizations. Supply s_i, demand d_j and storage b_j are measured in kilograms. Eligible pairs E require category compatibility and the implemented expiry gate. Distances D_ij are Haversine distances in kilometres, not road travel distances. Recipient priority is p_j. The operational quantities and priorities are assumptions in geographically grounded scenarios; they are not observed donation transactions.

The implemented weather multiplier is a clipped linear proxy. Temperature T is in degrees Celsius, relative humidity H in percent, rainfall R in millimetres per hour and wind W in kilometres per hour. Values are rounded to two decimals after clipping. This is not an implemented Arrhenius or Q10 model and is not calibrated food-safety guidance.

EQ: S = round₂(clip(1 + 0.075 max(T − 24,0) + 0.006 max(H − 60,0), 0.85, 3.5)). (1)
EQ: φ = round₂(clip(1 + 0.018 min(R,60) + 0.10 1[W > 40], 1, 2.2)). (2)
EQ: u_i = max(0.1, 1 − e_i/[48 max(0.5,1 + (S − 1)a_i)]). (3)

Here e_i is remaining expiry time in hours. Category coefficients a_i are 1.00 for cooked meals, 0.85 for dairy, 0.50 for produce, 0.45 for bakery and 0.10 for canned goods. Missing categories use 0.50. The application can provide synthetic diurnal weather when observations are unavailable; provenance must remain visible. Forecasts represent information available at decision time; ERA5 reanalysis is a post-event reference and must not be described as an available forecast.

For continuous allocations y_ij ≥ 0, the implemented weighted objective is:

EQ: maximize Σ_(i,j)∈E y_ij [10 + 5u_i p_j − 0.1D_ij φ]. (4)
EQ: Σ_j y_ij ≤ s_i; Σ_i y_ij ≤ min(d_j,b_j); y_ij ≤ 150 kg. (5)

Supply, category compatibility and individual transfer bounds also determine variable upper bounds. All variables are continuous: this formulation is an LP, despite historical ILP labels. The weighted objective is a model score; allocated mass denotes a plan rather than delivery or consumption.

For atomic allocation x_ij ∈ {0,1}, the implemented reward is:

EQ: g_ij = 10s_i/100 + 5u_i p_j − 0.1D_ij φ; U(x) = Σ_(i,j)∈E g_ij x_ij. (6)
EQ: Σ_j x_ij ≤ 1. (7)

The baseline has no shared recipient constraints. Its exact solution selects each source's highest positive eligible reward, or leaves that source unassigned. A single scan is linear in the eligible-pair count; exhaustive enumeration is a verification tool, not the strongest classical baseline. Storage-capacity binary allocation adds:

EQ: Σ_i s_i x_ij ≤ b_j. (8)

This couples sources sharing recipients. The implemented atomic extension omits recipient-demand and per-transfer vehicle limits. Its score therefore cannot be compared directly with the LP score, and its allocations may exceed recipient demand without violating its stated model.

## IV. Capacity-QUBO and Evaluation Method
The research capacity-QUBO uses exactly representable integer mass units q_i=s_i/Δ and C_j=b_j/Δ. Slack z_j must cover every integer in [0,C_j]. The verified small instance uses Δ=40 kg and capacities [2,1,1] units; slack weights are [1,1], [1] and [1]. The duplicated unit weights permit slack degeneracy, which matters when counting states.

EQ: E(x,z) = −U(x) + P₁ Σ_i Σ_(j<k) x_ij x_ik + P₂ Σ_j(Σ_i q_i x_ij + z_j − C_j)². (9)

Each exclusivity interaction is counted once. With positive integer quantities, complete slack coverage and nonnegative capacities, an overloaded recipient can be repaired by removing assignments and reselecting slack. Each unit of residual reduction reduces the squared integer penalty; removal loses at most the largest positive edge reward. Exclusivity can likewise be repaired without increasing the minimized capacity penalty. Thus penalties exceeding the maximum positive reward suffice under these assumptions; they are not a guarantee for arbitrary quantization or incomplete slack encodings. The saved small-instance choice P₁=P₂=27 is also verified exhaustively. The legacy baseline penalty is 3Mm, with M the maximum absolute reward and m the recipient count; a positive fallback handles all-zero rewards in current code.

The substitution x_k=(1−Z_k)/2 maps the polynomial to an Ising operator plus a constant. The constant must be retained when comparing energies. Qiskit displays bitstrings in reverse variable-index order. Allocation utility is recomputed from decoded assignments; taking the absolute value of a solver objective is not a valid decoding rule.

The saved classical evaluation contains 166 executions, not independent datasets: 15 instances and 53 distinct instance–weather–oracle cases. Paired urgency ablations fix supply, demand, capacity, eligibility, geography and transport friction. Full-weather comparisons change transport friction separately. A score computed under changing urgency coefficients is not a common-policy evaluation metric.

## V. Results and Discussion
The canonical four-by-four paired comparison changes no allocation under the saved heatwave urgency-only condition. Its larger reported urgency-weighted mass results from changed coefficients and does not demonstrate an improved plan. In the constructed bottleneck, highly perishable allocated mass increases from zero to 100 kg, total allocated mass is unchanged and distance-weighted allocation increases by 2,989.3601 kg km. This illustrates a modeled prioritization–transport trade-off, not measured spoilage avoidance.

FIGURE: weather_pairs.png | Fig. 1. Saved urgency-only comparisons: canonical no-effect case and constructed bottleneck. Changes are weather policy minus nominal policy; transport friction is fixed.

The capacity-QUBO ground state has utility 33.680657 and allocates 120 kg. The corresponding CBC result agrees with its allocation vector. There are 11 encoding-valid states out of 8,192, but only 10 feasible nine-bit allocation vectors out of 512. The distinction arises from slack representations. Ground-state probability requires both an optimal allocation and valid slack; optimal-allocation probability marginalizes slack.

FIGURE: capacity_sampling.png | Fig. 2. Empirical sampling frequencies for five depth-one runs and one exploratory depth-two run. Every execution uses 10,000 shots. Encoding feasibility, allocation feasibility and ground-state occurrence are distinct events.

The five depth-one executions record seven ground-state observations, 80 encoding-feasible observations and 1,128 allocation-feasible observations in 50,000 shots. All six runs must remain visible; zero observed counts do not imply zero underlying probability. The single depth-two run cannot establish a general depth trend. Penalized-energy ratios for infeasible states are not feasible-allocation approximation ratios.

The historical 15-qubit campaign concerns the separable baseline, not this capacity model. Its extraction searches feasible states represented in the distribution support. Extracted-optimum hits therefore differ from the probability of obtaining an optimum in a sample. Recalculation of all 20 saved runs gives extracted utility 100.6495 ± 0.5830 (sample standard deviation), 13/20 optimum hits within 0.001, and mean gap 0.3219% (median 0.00%). Mean wall time is 927.81 s and median 157.94 s. Excluding the anomalous run 11 changes the mean to 154.35 s; this sensitivity calculation is not a replacement for the full result. Initialization uses one NumPy generator seeded 42, drawing four angles uniformly on [0,π]; algorithm seeds span 0–19. The nominal setting is p=2, COBYLA maxiter=100 and exact Sampler probabilities without shot noise. Distribution reconstruction involved optimization reruns rather than merely evaluating saved original angles. The capacity records save six-decimal angles and selected state summaries, not complete histograms or full optimizer traces; exact replay is correspondingly limited.

## VI. Limitations and Conclusion
Weather urgency is a priority heuristic. Geographic and meteorological inputs do not turn assumed supplies, demands or capacities into operational records. Haversine distance omits road-network routing and vehicle scheduling. Atomic demand and vehicle constraints remain absent. The verified capacity-QUBO is research-only; the application's QAOA path implements the baseline formulation. Local browser and one-qubit smoke tests demonstrate software integration only and are excluded from research-performance claims.

The supported conclusion is that model choice changes allocation feasibility and that correct capacity encoding does not ensure useful shallow-QAOA sampling. Classical references and explicit provenance are essential to interpret these results. Field studies and independently calibrated weather effects remain future work.

## References
[1] E. Farhi, J. Goldstone, and S. Gutmann, “A Quantum Approximate Optimization Algorithm,” arXiv:1411.4028, 2014. https://arxiv.org/abs/1411.4028
[2] A. Lucas, “Ising formulations of many NP problems,” Frontiers in Physics, vol. 2, art. 5, 2014, doi: 10.3389/fphy.2014.00005.
