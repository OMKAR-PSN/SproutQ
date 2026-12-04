# SproutQ

ABSTRACT: Redistributing surplus perishable food requires allocation decisions that consider recipient capacity, transport distance, food-category compatibility and changing urgency. SproutQ combines a weather-dependent urgency proxy with continuous and binary optimization to support food recovery in urban resource systems. The continuous model uses PuLP/CBC to allocate divisible quantities in kilograms subject to supply, demand, storage and transfer bounds. The baseline binary model assigns each source atomically to at most one nongovernmental organization and represents eligible source–recipient pairs as a quadratic unconstrained binary optimization problem. Its source-exclusivity penalty admits a sufficiency argument and a source-wise exact solution. A storage-capacity extension couples assignments across sources and is evaluated classically and through a separate research QUBO. The classical evaluation contains 166 executions over 15 instances and 53 instance–weather–oracle cases. A constructed scarcity case shifts 100 kg toward highly perishable food under weather urgency, with an additional 2,989.36 kg km of transport, while a canonical control shows no allocation change. The three-source, three-recipient capacity experiment uses nine assignment and four slack qubits. Exhaustive enumeration and CBC agree on utility 33.680657 and 120 kg allocated. Five depth-one QAOA runs, each using 10,000 shots, produce seven ground-state observations and 1,128 allocation-feasible observations; one depth-two run is exploratory. Historical 15-qubit results are reported separately using their support-based extraction rule. The findings demonstrate the effects of allocation granularity, weather priorities and shared storage, while distinguishing exact encoding from sampled solution quality. Operational quantities are semi-synthetic and quantum execution uses a classical simulator.

KEYWORDS: circular economy; food redistribution; weather-aware optimization; quadratic unconstrained binary optimization; quantum approximate optimization algorithm.

## Introduction

Perishable-food redistribution focuses on ensuring that surplus food reaches suitable recipients before its quality and usability decline. Circular-economy strategies retain the value of edible food while reducing organic material entering disposal systems. UNEP identifies measurement and coordinated intervention as foundations for food-waste reduction [1]. Similarly, food waste deposited in landfills releases methane during anaerobic decomposition, emphasizing the environmental importance of diverting edible food from disposal [2]. These factors establish the broader motivation for redistribution rather than measurements of benefits achieved by a particular allocation algorithm.

SproutQ addresses this problem by incorporating weather conditions and transportation distance into food allocation. Weather inputs adjust source priorities through an implemented urgency proxy, while the distance between sources and nongovernmental organizations (NGOs) estimates transportation cost. The framework determines how food should be distributed between available sources and recipients. It focuses on allocation at a decision epoch rather than multi-stop route planning or fleet scheduling.

Two decision representations are examined. The continuous linear program permits kilogram splitting and shared recipient-capacity constraints. The baseline binary formulation uses one variable per eligible source–NGO pair and assigns each source to at most one recipient. Their utilities and feasible sets differ; QAOA is therefore evaluated against an exact solution of the same binary problem. A further binary extension enforces shared storage, making recipient competition explicit while retaining whole-source assignments.

The contributions are a weather-sensitive allocation framework, a continuous PuLP/CBC model, a scaled QUBO exclusivity penalty, and simulated QAOA evaluation. The penalty sufficiency proof and source-wise exact solution establish the baseline's structure. Controlled weather comparisons and a verified capacity-QUBO extend the evaluation to prioritization and shared resources. 

## Literature Survey

Research related to SproutQ covers perishable supply chains, vehicle routing, mathematical optimization and quantum computing. Table I summarizes the relevant studies and tools.

Farhi, Goldstone and Gutmann introduced QAOA, which alternates parameterized cost and mixer operations [3]. Their work provides the theoretical foundation for the binary optimization experiment. A reference solution of the same binary objective is needed to interpret the returned assignment. Lucas describes Ising formulations for combinatorial optimization and represents constraints through energy penalties [4]. This supports source-exclusivity encoding; SproutQ's coefficient-dependent penalty rule is specific to its reward and conflict structure.

PuLP provides a framework for linear and mixed-integer model construction [5]. SproutQ uses it to express continuous kilogram quantities and supply, demand and storage limits. Weather sensitivity enters through application-specific coefficients and can be handled within classical optimization. Clarke and Wright developed a savings-based heuristic for routing capacity-constrained vehicles from a central depot [6]. That work supplies transportation-planning context, whereas SproutQ uses point-to-point distance in assignment rewards.

Zhou et al. investigated QAOA performance, parameter initialization and classical optimization on MaxCut instances [7]. Their work motivates explicit optimizer settings and repeated runs; its problem structure differs from source-separable assignment. Blackburn and Scudder examined fresh-produce logistics using the marginal value of time [8]. Their distinction between responsive operations before cooling and efficient operations after cooling supports deterioration-sensitive planning, while addressing supply-chain design rather than donor-to-NGO assignment.

TABLE1

Food-rescue modeling also benefits from empirical supply information. Phillips, Hoenigman and Higbee used food-bank records to study redistribution through simulation [9], linking recovery to supply dynamics, expiry and transport. SproutQ instead evaluates fixed allocation snapshots. Its geographically grounded cases combine public coordinate and weather inputs with documented operational assumptions, allowing controlled comparisons of weather policies and allocation constraints.

## Proposed Methodology and Continuous Allocation

### A. System overview and architecture

SproutQ uses food supplies, NGO requirements, categories, geographical coordinates and weather inputs. Category compatibility identifies eligible source–NGO pairs. Weather conditions and category sensitivity determine source urgency and transportation friction. Both optimization branches use shared input records but generate different forms of allocation results.

As shown in Fig. 1, shared preprocessing feeds the continuous PuLP/CBC branch and atomic classical/QAOA branches. Outputs are kilogram allocations or decoded whole-source assignments, with independently checked feasibility and utility. The LP solution is not converted into the QUBO. Capacity-QUBO experiments follow a distinct research path.

FIG1

A web interface supports data entry and visualization. Local browser checks exercised the three classical modes, comparison with unavailable quantum execution, backend-loss recovery and a bounded one-qubit simulator request. Displayed utilities were checked against actual API responses. These are functional integration checks; they are separate from the scientific experiments and do not measure sustained interface performance.

### B. Sets, variables and weather-dependent urgency

Let I be the source set, G the NGO set and E ⊆ I × G the eligible pairs after category and expiry filtering. Source i has supply sᵢ and urgency uᵢ. NGO j has demand dⱼ, storage bⱼ and priority pⱼ. Supplies, demands and storage are in kilograms; Dᵢⱼ is Haversine distance in kilometres. The per-transfer bound is v, and φ denotes weather-dependent transit friction.

The implemented thermal/humidity and transport-friction proxies are given in (1)–(2). Temperature T is in degrees Celsius, humidity H in percent, rainfall R in mm/h and wind W in km/h. A and B denote the unclipped expressions; clip limits them to the specified ranges and round₂ rounds to two decimal places. This formulation uses explicit linear weather sensitivities rather than an Arrhenius or Q₁₀ rate model.

EQ 1

EQ 2

Remaining expiry eᵢ is measured in hours. An explicitly expired source, eᵢ ≤ 0, is excluded; missing expiry defaults to 24 h for urgency calculation. Category sensitivity aᵢ is 1.00 for cooked meals, 0.85 for dairy, 0.50 for produce, 0.45 for bakery and 0.10 for canned goods; unknown categories use 0.50. Equation (3) adjusts effective remaining expiry and retains a minimum urgency of 0.1 for eligible food.

EQ 3

### C. Allocation objective and constraints

For each eligible pair, yᵢⱼ denotes kilograms allocated from source i to NGO j. The objective is (4), with fixed coefficients 10 for quantity, 5 for urgency weighted by recipient priority, and 0.1 for distance weighted by friction. These coefficients define the implemented scoring policy. Weather is fixed within a decision epoch, preserving linearity. The objective is weighted utility rather than a physical mass or emissions measure.

EQ 4

Allocations from each source cannot exceed supply. Each recipient is limited by both demand and storage, and each transfer has an experimental bound v = 150 kg:

EQ 5

The aggregate bounds also imply each transfer cannot exceed the participating source's supply or recipient's demand and storage. All decision variables are continuous. Although PuLP/CBC supports mixed-integer optimization, this SproutQ model is an LP. It allows a source to divide its donation among multiple NGOs, while shared recipient bounds link allocations from different sources. The per-transfer bound does not represent a shared vehicle capacity or delivery schedule.

If all eligible coefficients for a source are nonpositive, the LP can leave supply unallocated. With positive coefficients, shared demand and storage may shift quantities toward other NGOs. Controlled ablations evaluate changing urgency while fixing the remaining inputs.

## Binary Assignment and QUBO Formulation

### A. Baseline atomic assignments and utility

For each eligible pair, xᵢⱼ ∈ {0,1} indicates whether source i is assigned atomically to NGO j. Define Jᵢ = {j : (i,j) ∈ E}, m = |G| and n = |E|. Category-incompatible and expired pairs are omitted before encoding. Each eligible pair requires one assignment variable and one qubit in the baseline representation. The original utility U and reward gᵢⱼ are:

EQ 6

The supply term is normalized by 100 when supply is in kilograms. Unlike the LP, this objective rewards whole-source selection rather than every allocated kilogram. Each source can be assigned to at most one recipient:

EQ 7

This permits a source to remain unassigned when no eligible recipient offers positive reward. The baseline does not impose aggregate NGO demand or storage constraints. Multiple sources may therefore select the same recipient even if their combined supply exceeds its storage. Category filtering alone cannot enforce shared limits.

### B. Source-exclusivity penalty and exact reference

Following penalty-based encoding [4], the baseline maximizing objective is represented equivalently as minimized energy:

EQ 8

Each conflicting pair j < k in Jᵢ is counted once. Selecting k recipients for a source activates k(k − 1)/2 penalties; zero or one contributes none. The current implementation stores the equivalent maximizing QUBO, with positive linear rewards and negative pair penalties. Energy comparisons therefore require an explicit sign convention. The automatic penalty is:

EQ 9

For M > 0 and m ≥ 1, every global minimum satisfies exclusivity. If a source has k ≥ 2 selected assignments, removing xᵢᵣ changes minimized energy by gᵢᵣ − P(k − 1). Since gᵢᵣ ≤ M and P > M, this change is negative. Every violating state admits an improving removal. The current code uses P = 1 when all rewards vanish, closing the degenerate case described in the earlier formulation. Empty eligible sets return no assignments.

The baseline conflict graph has one vertex per eligible pair, with edges only between assignments from the same source. Each source induces a clique, and the original utility separates across sources. Its exact optimum is:

EQ 10

An empty Jᵢ contributes zero. A scan of all eligible rewards solves this model in O(|E|) time. Exhaustive enumeration verifies the encoding but is not the strongest classical reference. The penalty proof concerns global minima, whereas the measured QAOA output must still be checked independently.

### C. Shared storage and capacity-QUBO

The capacity-aware binary extension adds aggregate storage:

EQ 11

Sources now compete for shared recipient headroom, so the capacity model is not source-separable. Whole batches, eligibility and source exclusivity remain enforced. Recipient-demand and per-transfer vehicle bounds are absent from this atomic extension. CBC solves the resulting binary allocation model using the same reward coefficients as the baseline.

For the research QUBO, choose a mass unit Δ such that qᵢ = sᵢ/Δ is a positive integer and Cⱼ = bⱼ/Δ a nonnegative integer. Slack zⱼ must represent every integer in [0,Cⱼ]. The encoding is:

EQ 12

The verified instance uses Δ = 40 kg, capacities [2,1,1] units and slack weights [1,1], [1], [1]. Nine assignment bits and four slack bits give 13 qubits. Complete slack coverage permits exact residual representation; duplicate unit weights can represent one residual in two ways.

With slack reselected optimally, removing an assignment cannot increase the capacity penalty. For an overloaded recipient, positive integer quantities ensure that removing an assignment reduces a positive squared residual by at least one. Its reward loss is bounded by the largest positive edge reward. Thus both penalties exceeding that reward suffice to repair exclusivity and capacity violations under the stated integer/slack assumptions. The saved choice P₁ = P₂ = 27 exceeds max|gᵢⱼ| = 21.287287 and is checked exhaustively. A diagnostic P₁ = 20, P₂ = 0.5 produces an infeasible minimum.

### D. Ising mapping

Enumerating assignment and slack bits by k and substituting (13) maps the QUBO to a diagonal Ising cost. Linear terms produce single-qubit Z terms; quadratic terms produce ZZ interactions and additional linear and constant terms.

EQ 13

For example, a baseline penalty product becomes P(1 − Zₑ − Zf + ZₑZf)/4. Additive constants do not change the minimizing assignment but are retained when comparing energies. Qiskit's displayed bitstrings reverse variable-index order; decoding accounts for this before utility and feasibility evaluation.

## Experimental Setup and QAOA Implementation

### A. Scenarios and classical comparisons

The saved classical suite comprises 166 executions over 15 instances and 53 distinct instance–weather–oracle cases, not 166 independent datasets. Ten geographically grounded, semi-synthetic scenarios include six Pune 4×4 cases, three Pune 12×16 tight-capacity cases and one Delaware 10×10 case. Two canonical and three synthetic cases provide controls and capacity stress tests. Pune coordinates are curated neighborhood/landmark centroids; Delaware recipient anchors use the Food Bank of Delaware partner dataset drmh-cny3 [10]. Quantities, expiry, priority, demand, storage and compatibility profiles are frozen assumptions.

Historical weather comes through Open-Meteo [11]; previous-day-one forecasts represent information predicted approximately 24 h before valid time [12]. ERA5 provides post-event oracle weather [13]. Scenario manifests preserve inputs and provenance. Application demo/fallback weather is explicitly synthetic and is not used as a weather observation in these experiments.

Classical policies include no-urgency and nominal-urgency LP, urgency-only and full-weather LP, greedy rules, source-wise exact binary and capacity binary. Urgency-only pairs fix supply, eligibility, demand, storage, geography and transport friction. Results are selected to include a no-effect control, scarcity/prioritization case, capacity-binding case and larger geographically grounded cases. Table II uses matched nominal weather for model comparisons and separate labels for weather ablations.

### B. Cost and mixer layers

The register is initialized by Hadamard gates to an equal superposition. Each QAOA layer applies exp(−iγᵣC), followed by exp(−iβᵣB), with the transverse-field mixer B = ΣₖXₖ [3]. Cost blocks include Z rotations from linear terms and ZZ rotations from interactions. The mixer applies X rotations, allowing transitions among binary configurations. For Ising coefficients h and J, the capacity implementation uses RZ(2γh), RZZ(2γJ) and RX(2β).

The historical baseline uses 15 qubits and p = 2, with four variational parameters. Its original three-wire-plus-ellipsis schematic is retained in supplementary material as the 15-qubit baseline illustration. It is not the circuit specification for the capacity experiment. Layer count refers to ansatz repetitions, not transpiled hardware gate depth.

Capacity QAOA uses Qiskit 0.45.3 and Aer 0.13.3 in the isolated Python 3.11.6 environment, with NumPy 1.26.4 and SciPy 1.11.4. Each seed initializes gamma and beta angles uniformly on [0,π] using NumPy's default generator. COBYLA minimizes exact statevector expected energy with a budget of 200 evaluations. Final circuits use 10,000 AerSimulator shots per run. Five p = 1 runs use seeds 42–46; the p = 2 run with seed 42 is exploratory.

Classical runs use Python 3.13.7 and PuLP 3.3.2/CBC. Recorded host evidence lists Windows and 16 logical processors, but not the CPU model or RAM. Classical timings include edge calculation, model build, solve and validation. Capacity-QAOA timings begin after Ising construction and cover optimization and final sampling. They are reported with their scopes rather than used as an end-to-end speed comparison.

### C. Decoding and evaluation measures

For a returned assignment, utility is recomputed from the original rewards. Selected recipients are counted per source, and aggregate storage is checked for capacity models. Allocation feasibility ignores slack; encoding feasibility also requires the exact slack balance. Ground-state occurrence requires an optimal full encoding. Expected penalized energy and decoded feasible utility describe different quantities; taking an absolute solver objective is not a decoding rule.

For a nonzero exact binary reference U*, the feasible-assignment gap is:

EQ 14

A zero reference requires an absolute difference or an explicit zero-reference convention. Capacity experiments report measured shot frequencies directly. The historical campaign instead uses exact Sampler probabilities and searches feasible represented candidates above a 10⁻⁶ probability cutoff for the best utility. Its extracted-optimum hit rate is not an optimum-sampling probability.

## Results and Discussion

### A. Classical allocation and weather effects

TABLE2

In the canonical 4×4 control, nominal and heatwave urgency-only LP allocate the same 535 kg along the same edges. Urgency-weighted mass increases from 454.17 to 492.51 because its coefficients change. This distinguishes a score change from a changed allocation. In the constructed scarcity case, total allocated mass remains 100 kg, but urgency shifts that mass toward highly perishable food. Transport increases by 2,989.36 kg km. Figure 2 shows the allocation response together with its distance trade-off.

FIG2

The capacity-binding 3×3 case shows why shared storage matters. The separable binary baseline allocates 200 kg with 120 kg aggregate overload. Capacity binary allocates 120 kg with zero overload, whereas divisible LP uses 160 kg. Whole-batch decisions cannot pack an 80-kg batch into separate 40-kg residual spaces. The nominal tight Pune and Delaware cases similarly allocate 570 versus 1,325 kg and 155 versus 700 kg under capacity binary and LP. These differences reflect model granularity and objective structure, not a comparison of equivalent utility scales.

In larger urgency-only LP comparisons, shipped mass remains unchanged while transport decreases by 6.84 kg km in tight Pune and 534.66 kg km in Delaware. Weather-sensitive reallocation therefore need not increase transport. Under common realized-weather coefficients, the tight Pune monsoon forecast and fixed policies tie; the oracle improves utility by only 0.0216.

### B. Capacity-QUBO and sampled outcomes

Enumeration of all 8,192 full states finds 11 encoding-valid states and 10 feasible assignment vectors among 512 nine-bit vectors. Slack degeneracy explains the different counts. The unique ground state has original utility 33.680657 and allocates 120 kg, agreeing with CBC. Polynomial and Ising energies agree within 4.55 × 10⁻¹³ after including the offset. The optimum sends 40 kg from source 1 to recipient 2 and 80 kg from source 2 to recipient 1, leaving source 3 unassigned.

TABLE3

Table III gives all six executions. Across the five p = 1 runs, 1,128/50,000 shots are allocation-feasible (2.256%), 80/50,000 are encoding-feasible (0.160%) and 7/50,000 are ground states (0.014%). There are 89 optimal-assignment observations irrespective of slack. The p = 1 seed-42 entry appears twice in the raw results and is counted once in these aggregates.

FIG3

Figure 3 separates unrelated seeds and exposes rare ground-state counts. The single p = 2 run produces 698 allocation-feasible and 78 encoding-feasible shots, with zero ground-state observations. Its exact ground-state probability is approximately 0.000109, so zero observed counts do not imply zero underlying probability. Two p = 1 runs reach the evaluation budget without optimizer success. The results establish exact encoding while showing that shallow sampling and global optimality are separate outcomes.

### C. Historical baseline and model interpretation

The historical 15-qubit campaign used p = 2, COBYLA budget 100 and exact Sampler probabilities without shot noise. One NumPy generator seeded 42 drew four initial angles uniformly on [0,π], with algorithm seeds 0–19. Recalculation of the 20 saved runs gives extracted utility 100.6495 ± 0.5830 (sample standard deviation), 13/20 optimum hits within 0.001 and mean gap 0.3219% (median zero). The exact reference is 100.974595. These support-extracted values remain separate from capacity shot frequencies.

Mean historical wall time is 927.81 s and median 157.94 s. Excluding anomalous run 11 changes the mean to 154.35 s; the full result is retained. A statevector contains 2ⁿ complex amplitudes, so simulator memory grows exponentially with qubits. This resource requirement does not make the baseline assignment intrinsically difficult: its exact source-wise scan is linear in eligible pairs. Shared storage couples source decisions, as demonstrated by the matched capacity comparisons reported here.

For food allocation, the practical contribution is the explicit choice between splitting quantities and preserving whole batches, together with visible recipient competition. Weather priorities change which food moves under scarcity, with network-dependent transport consequences. Independent validation and matched classical references make the resulting plans interpretable.

### D. Limitations

Operational quantities, expiry, priorities and recipient capacities are semi-synthetic; public coordinates and weather do not constitute observed donation transactions. The urgency proxy is uncalibrated and does not certify food safety. Haversine distance omits road routing and scheduling. The atomic baseline omits shared storage, demand and vehicle bounds; the capacity extension adds storage but still omits demand and vehicle-transfer constraints. These choices restrict how the plans can be interpreted in an operating food-recovery service.

Capacity-QAOA evaluation covers one small synthetic instance on a noiseless classical simulator, with five depth-one runs and one exploratory depth-two run. The capacity-QUBO is research-only and is not integrated into the application's baseline QAOA path. Saved capacity records contain rounded angles, selected states and summary statistics, rather than complete shot histograms and optimizer traces. Historical distribution reconstruction involved optimization reruns rather than replay of the original final angles. Timing boundaries differ across methods, and the host record lacks CPU-model and memory details. Broader operational and computational conclusions require additional matched evidence.

## Conclusion

SproutQ combines weather-dependent urgency, continuous kilogram allocation and atomic binary optimization for surplus-food redistribution. The baseline penalty proof and source-wise reference clarify exclusivity, while shared storage introduces competition between sources. Controlled comparisons show both unchanged allocations and a scarcity-driven shift of 100 kg with a measurable modeled transport trade-off. The 13-qubit capacity encoding agrees with the classical optimum at utility 33.680657 and 120 kg, and repeated QAOA runs distinguish feasible assignments from valid encodings and rare ground-state samples. These results support explicit model selection and reproducible allocation evaluation. Future work will combine operational records, calibrated urgency and routing with broader matched capacity experiments.

## REFERENCES

[1] United Nations Environment Programme, Food Waste Index Report 2024. Nairobi, Kenya: UNEP, 2024.

[2] U.S. Environmental Protection Agency, Quantifying Methane Emissions from Landfilled Food Waste, EPA-600-R-23-064, Oct. 2023.

[3] E. Farhi, J. Goldstone, and S. Gutmann, “A quantum approximate optimization algorithm,” arXiv:1411.4028, 2014.

[4] A. Lucas, “Ising formulations of many NP problems,” Frontiers in Physics, vol. 2, art. 5, 2014, doi: 10.3389/fphy.2014.00005.

[5] PuLP Development Team, “Optimization with PuLP.” Accessed: Nov. 12, 2026. [Online]. Available: https://coin-or.github.io/pulp/

[6] G. Clarke and J. W. Wright, “Scheduling of vehicles from a central depot to a number of delivery points,” Operations Research, vol. 12, no. 4, pp. 568–581, 1964, doi: 10.1287/opre.12.4.568.

[7] L. Zhou, S.-T. Wang, S. Choi, H. Pichler, and M. D. Lukin, “Quantum approximate optimization algorithm: Performance, mechanism, and implementation on near-term devices,” Physical Review X, vol. 10, art. 021067, 2020, doi: 10.1103/PhysRevX.10.021067.

[8] J. Blackburn and G. Scudder, “Supply chain strategies for perishable products: The case of fresh produce,” Production and Operations Management, vol. 18, no. 2, pp. 129–137, 2009, doi: 10.1111/j.1937-5956.2009.01016.x.

[9] C. Phillips, R. Hoenigman, and B. Higbee, “Food redistribution as optimization,” University of Colorado, Tech. Rep. CU-CS-1085-11, arXiv:1108.5768, 2011.

[10] State of Delaware, “Food Bank of Delaware Agency Partners,” Delaware Open Data, dataset drmh-cny3. Retrieved: Nov. 10, 2026. [Online]. Available: https://data.delaware.gov/d/drmh-cny3

[11] Open-Meteo, “Historical weather API.” Accessed: Nov. 12, 2026. [Online]. Available: https://open-meteo.com/en/docs/historical-weather-api

[12] Open-Meteo, “Previous runs API.” Accessed: Nov. 12, 2026. [Online]. Available: https://open-meteo.com/en/docs/previous-runs-api

[13] H. Hersbach et al., “The ERA5 global reanalysis,” Quarterly Journal of the Royal Meteorological Society, vol. 146, no. 730, pp. 1999–2049, 2020, doi: 10.1002/qj.3803.
