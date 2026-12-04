# Equation index

Images are not native editable Word math. PNG exports are 600 dpi with vector masters.

## (1) Section III
T degrees C; H percent; S dimensionless

LaTeX: `S=\operatorname{round}_2[\operatorname{clip}(A,0.85,3.5)]\\A=1+0.075\max(T-24,0)\\\quad+0.006\max(H-60,0)`

Code: `src/weather_service.py`

## (2) Section III
R mm/h, W km/h; friction dimensionless

LaTeX: `\phi=\operatorname{round}_2[\operatorname{clip}(B,1,2.2)]\\B=1+0.018\min(R,60)+0.10\mathbf{1}_{W>40}`

Code: `src/weather_service.py`

## (3) Section III
e expiry hours; a category sensitivity

LaTeX: `u_i=\max\left(0.1,1-\frac{e_i}{48\max(0.5,1+(S-1)a_i)}\right)`

Code: `src/classical_solver.py`

## (4) Section III
y kg; D km; p priority; weighted utility

LaTeX: `\max_y\ \sum_{(i,j)\in E}y_{ij}[10+5u_i p_j-0.1D_{ij}\phi]`

Code: `src/classical_solver.py`

## (5) Section III
s,d,b kg; 150-kg per-edge bound

LaTeX: `\sum_j y_{ij}\leq s_i,\quad\sum_i y_{ij}\leq\min(d_j,b_j),\\0\leq y_{ij}\leq150\quad ((i,j)\in E)`

Code: `src/classical_solver.py`

## (6) Section IV
g batch reward; U original atomic utility

LaTeX: `g_{ij}=10s_i/100+5u_i p_j-0.1D_{ij}\phi,\\U(x)=\sum_{(i,j)\in E}g_{ij}x_{ij}`

Code: `src/classical_solver.py`

## (7) Section IV
binary x; source exclusivity

LaTeX: `\sum_jx_{ij}\leq1,\quad x_{ij}\in\{0,1\}`

Code: `src/classical_solver.py`

## (8) Section IV
baseline minimized energy; P exclusivity penalty

LaTeX: `\mathcal{E}_0(x)=-U(x)+P\sum_i\sum_{j<k}x_{ij}x_{ik}`

Code: `src/quantum_solver.py`

## (9) Section IV
M maximum absolute reward; m recipient count

LaTeX: `M=\max_{(i,j)\in E}|g_{ij}|,\\P=3Mm\ (M>0),\qquad P=1\ (M=0)`

Code: `src/quantum_solver.py`

## (10) Section IV
source-wise exact baseline optimum; empty J contributes zero

LaTeX: `U_0^*=\sum_i\max\left(0,\max_{j\in J_i}g_{ij}\right)`

Code: `src/classical_solver.py`

## (11) Section IV
shared storage b kg; whole-batch s kg

LaTeX: `\sum_i s_i x_{ij}\leq b_j\quad (\mathrm{each\ recipient}\ j)`

Code: `src/classical_solver.py`

## (12) Section IV
q=s/40; C=b/40 integer units; z exact slack; P1,P2 penalties

LaTeX: `\mathcal{E}(x,z)=-U(x)+P_1\sum_i\sum_{j<k}x_{ij}x_{ik}\\\quad+P_2\sum_j\left(\sum_iq_ix_{ij}+z_j-C_j\right)^2`

Code: `sanket_2026/scripts/03_qubo_verification.py`

## (13) Section IV
Z spin; alpha constant offset; h,J Ising coefficients

LaTeX: `x_k=(1-Z_k)/2,\\\mathcal{E}=\alpha+\sum_kh_kZ_k+\sum_{k<\ell}J_{k\ell}Z_kZ_\ell`

Code: `sanket_2026/scripts/03_qubo_verification.py`

## (14) Section V
decoded feasible utility; nonzero exact reference U*

LaTeX: `\operatorname{Gap}(\%)=100\,\frac{U^*-U(\hat{x})}{|U^*|}`

Code: `research_revision/scripts/05c_postprocess_distribution.py`