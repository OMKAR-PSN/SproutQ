# Equation index

Images are not native Word equations. All PNGs exported at 600 dpi, with SVG/PDF masters.

## (1) — Section III
T (degrees C), H (%); S and auxiliary A dimensionless

LaTeX: `S=\operatorname{round}_2[\operatorname{clip}(A,0.85,3.5)] ; A=1+0.075\max(T-24,0) ; \quad+0.006\max(H-60,0)`

Implementation: src/weather_service.py

## (2) — Section III
R (mm/h), W (km/h); friction and B dimensionless

LaTeX: `\phi=\operatorname{round}_2[\operatorname{clip}(B,1,2.2)] ; B=1+0.018\min(R,60)+0.10\mathbf{1}_{W>40}`

Implementation: src/weather_service.py

## (3) — Section III
e expiry hours; a category sensitivity; u dimensionless

LaTeX: `u_i=\max\left(0.1,1-\frac{e_i}{48\max(0.5,1+(S-1)a_i)}\right)`

Implementation: src/classical_solver.py

## (4) — Section III
y kg, D km, p priority; score in arbitrary utility units

LaTeX: `\max_y\ \sum_{(i,j)\in E}y_{ij}[10+5u_i p_j-0.1D_{ij}\phi]`

Implementation: src/classical_solver.py

## (5) — Section III
s supply, d demand, b storage, all kg; 150 kg per edge

LaTeX: `\sum_j y_{ij}\leq s_i,\quad\sum_i y_{ij}\leq\min(d_j,b_j), ; 0\leq y_{ij}\leq150\quad ((i,j)\in E)`

Implementation: src/classical_solver.py

## (6) — Section III
g reward per batch; U original binary utility

LaTeX: `g_{ij}=10s_i/100+5u_i p_j-0.1D_{ij}\phi, ; U(x)=\sum_{(i,j)\in E}g_{ij}x_{ij}`

Implementation: src/classical_solver.py

## (7) — Section III
x binary, at most one recipient per source

LaTeX: `\sum_jx_{ij}\leq1,\quad x_{ij}\in\{0,1\}`

Implementation: src/classical_solver.py

## (8) — Section III
whole batch s kg, aggregate b kg

LaTeX: `\sum_i s_i x_{ij}\leq b_j\quad (\mathrm{each\ recipient}\ j)`

Implementation: src/classical_solver.py

## (9) — Section IV
q=s/40 and C=b/40 integer units; z residual slack; P penalty in utility units

LaTeX: `\mathcal{E}(x,z)=-U(x)+P_1\sum_i\sum_{j<k}x_{ij}x_{ik} ; \quad+P_2\sum_j\left(\sum_iq_ix_{ij}+z_j-C_j\right)^2`

Implementation: sanket_2026/scripts/03_qubo_verification.py

## (10) — Section IV
Z spin eigenvalue, h and J Ising coefficients, alpha constant offset

LaTeX: `x_k=(1-Z_k)/2, ; \mathcal{E}=\alpha+\sum_kh_kZ_k+\sum_{k<\ell}J_{k\ell}Z_kZ_\ell`

Implementation: sanket_2026/scripts/03_qubo_verification.py