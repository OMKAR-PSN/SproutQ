from pathlib import Path
import csv
import json
import re
import shutil
import subprocess
from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).parent.parent
OUT = ROOT / "manuscript_revision" / "submission_candidate"
FIG = OUT / "figures"
EQ = OUT / "equations"
TAB = OUT / "tables"
OUT.mkdir(exist_ok=True)
for directory in (FIG, EQ, TAB):
    directory.mkdir(exist_ok=True)

TEMPLATE = ROOT / "manuscript_revision" / "IEEE_template_normalized.docx"
SOURCE = ROOT / "manuscript_revision" / "SproutQ_Reference_Draft.md"


def shade(cell, fill="E7EAF0"):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_text(cell, text, bold=False, size=6.5):
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(str(text))
    r.bold = bold
    r.font.size = Pt(size)
    r.font.name = "Arial"
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def add_table(doc, title, headers, rows, note):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(1)
    r = p.add_run(title)
    r.bold = True
    r.font.size = Pt(7.5)
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    for cell, header in zip(table.rows[0].cells, headers):
        set_cell_text(cell, header, bold=True)
        shade(cell)
    for row in rows:
        cells = table.add_row().cells
        for cell, value in zip(cells, row):
            set_cell_text(cell, value)
    note_p = doc.add_paragraph(note)
    note_p.paragraph_format.space_before = Pt(0)
    note_p.paragraph_format.space_after = Pt(2)
    for run in note_p.runs:
        run.italic = True
        run.font.size = Pt(6.2)
    return table


def add_heading(doc, text):
    p = doc.add_paragraph(text, style="Heading 1")
    p.paragraph_format.keep_with_next = True
    return p


def add_body(doc, text):
    p = doc.add_paragraph(text, style="Body Text")
    p.paragraph_format.widow_control = True
    return p


def create_assets():
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

    fig, ax = plt.subplots(figsize=(7.1, 4.3), dpi=220)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis("off")

    def box(x, y, w, h, text, color):
        patch = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.08",
                               linewidth=0.8, edgecolor="#263238", facecolor=color)
        ax.add_patch(patch)
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=7.1,
                wrap=True, color="#17202A")
        return (x + w / 2, y + h / 2)

    def arrow(a, b):
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=10,
                                     linewidth=0.7, color="#455A64"))

    source = box(0.3, 5.7, 2.0, 1.0, "Source + recipient\\nrecords", "#DCEAF7")
    weather = box(0.3, 3.9, 2.0, 1.0, "Weather inputs\\n(provenance)", "#E8F5E9")
    filt = box(3.0, 4.8, 2.0, 1.0, "Eligibility filter +\\nurgency / friction", "#FFF3CD")
    lp = box(6.0, 6.0, 2.0, 0.9, "Continuous LP\\n(divisible kg)", "#D9EAD3")
    atomic = box(6.0, 4.7, 2.0, 0.9, "Atomic binary\\n(classical)", "#D9EAD3")
    qubo = box(6.0, 3.4, 2.0, 0.9, "Capacity-QUBO\\n(research only)", "#FCE4EC")
    valid = box(8.5, 4.7, 1.2, 1.4, "Decode +\\nvalidate\\nutility", "#EDE7F6")
    output = box(8.5, 2.4, 1.2, 1.2, "Allocation /\\nstatus", "#DCEAF7")
    arrow((2.3, 6.2), (3.0, 5.35)); arrow((2.3, 4.4), (3.0, 5.15))
    arrow((5.0, 5.3), (6.0, 6.35)); arrow((5.0, 5.3), (6.0, 5.05)); arrow((5.0, 5.0), (6.0, 3.75))
    arrow((8.0, 5.05), (8.5, 5.35)); arrow((9.1, 4.7), (9.1, 3.6))
    ax.text(6.0, 2.0, "The deployed application uses the LP and classical binary branches.\\n"
            "The capacity-QUBO is an independently verified research module.", fontsize=6.7,
            ha="center", color="#455A64")
    fig.savefig(FIG / "architecture.png", bbox_inches="tight", facecolor="white")
    fig.savefig(FIG / "architecture.pdf", bbox_inches="tight", facecolor="white")
    fig.savefig(FIG / "architecture.svg", bbox_inches="tight", facecolor="white")
    plt.close(fig)

    equations = [
        r"S=\operatorname{round}_2\!\left[\operatorname{clip}\!\left(1+0.075\max(T-24,0)+0.006\max(H-60,0),\,0.85,\,3.5\right)\right]",
        r"\phi=\operatorname{round}_2\!\left[\operatorname{clip}\!\left(1+0.018\min(R,60)+0.10\,\mathbf{1}_{W>40},\,1,\,2.2\right)\right]",
        r"u_i=\max\!\left(0.1,\,1-\frac{e_i}{48\max(0.5,\,1+(S-1)a_i)}\right)",
        r"\max\ \sum_{(i,j)\in E} y_{ij}\left[10+5u_i p_j-0.1D_{ij}\phi\right]",
        r"\sum_jy_{ij}\leq s_i,\quad\sum_i y_{ij}\leq\min(d_j,b_j),\quad 0\leq y_{ij}\leq150",
        r"g_{ij}=10s_i/100+5u_i p_j-0.1D_{ij}\phi,\quad U(x)=\sum_{(i,j)\in E}g_{ij}x_{ij}",
        r"\sum_jx_{ij}\leq1,\qquad \sum_i s_i x_{ij}\leq b_j",
        r"E(x,z)=-U(x)+P_1\sum_i\sum_{j<k}x_{ij}x_{ik}+P_2\sum_j\left(\sum_iq_ix_{ij}+z_j-C_j\right)^2",
        r"x_k=(1-Z_k)/2,\qquad E(x,z)=\alpha+\sum_k h_kZ_k+\sum_{k<\ell}J_{k\ell}Z_kZ_\ell",
    ]
    latex_lines = []
    for idx, expression in enumerate(equations, 1):
        fig, ax = plt.subplots(figsize=(5.8, 0.47), dpi=600)
        ax.axis("off")
        ax.text(0.01, 0.5, f"${expression}$", fontsize=12, ha="left", va="center",
                color="black")
        fig.savefig(EQ / f"eq_{idx:02d}.png", dpi=600, bbox_inches="tight",
                    pad_inches=0.04, facecolor="white")
        plt.close(fig)
        latex_lines.append(f"({idx}) {expression}")
    (EQ / "equations.tex").write_text("\n\n".join(latex_lines), encoding="utf-8")
    index = ["# Equation index", "", "| No. | Location | Variables and units | Code/formulation |",
             "|---|---|---|---|"]
    locations = [
        ("III-A", "T °C, H %, S dimensionless", "src/weather_service.py"),
        ("III-A", "R mm h−1, W km h−1, φ dimensionless", "src/weather_service.py"),
        ("III-A", "e hours, a category coefficient", "src/classical_solver.py"),
        ("III-B", "y kg; D km; p dimensionless", "src/classical_solver.py"),
        ("III-B", "s,d,b kg; transfer cap 150 kg", "src/classical_solver.py"),
        ("III-C", "s kg; u,p,φ dimensionless", "src/classical_solver.py"),
        ("III-C", "x binary; s kg; b kg", "src/classical_solver.py"),
        ("IV-A", "q,C,z integer units; P utility units", "sanket_2026/scripts/03_qubo_verification.py"),
        ("IV-A", "Z Ising spin; α offset", "research_revision/results/raw/qubo_ising_offset.json"),
    ]
    for i, (loc, vars_, code) in enumerate(locations, 1):
        index.append(f"| {i} | {loc} | {vars_} | `{code}` |")
    (EQ / "EQUATION_INDEX.md").write_text("\n".join(index), encoding="utf-8")

    # Reuse audited plot exports, while keeping source copies in the candidate.
    for name in ("weather_pairs", "capacity_sampling"):
        for suffix in (".png", ".pdf", ".svg"):
            src = ROOT / "manuscript_revision" / "figures" / f"{name}{suffix}"
            if src.exists():
                shutil.copy2(src, FIG / src.name)
    # Replace the inherited line chart: seeds and depths are categorical runs.
    import numpy as np
    labels = ["p1/42", "p1/43", "p1/44", "p1/45", "p1/46", "p2/42"]
    allocation = np.array([2.40, 2.28, 2.37, 1.61, 2.62, 6.98])
    encoding = np.array([0.07, 0.31, 0.03, 0.18, 0.21, 0.78])
    ground = np.array([0.01, 0.06, 0.00, 0.00, 0.00, 0.00])
    x = np.arange(len(labels))
    fig, ax = plt.subplots(figsize=(6.3, 3.2), dpi=220)
    width = 0.24
    ax.bar(x - width, allocation, width, label="Allocation feasible", color="#2A78B8")
    ax.bar(x, encoding, width, label="Encoding feasible", color="#E67E22")
    ax.bar(x + width, ground, width, label="Ground state", color="#2E9B45")
    ax.set_xticks(x, labels)
    ax.set_ylabel("Measured frequency (%)")
    ax.set_xlabel("Depth / seed (p2: exploratory single run)")
    ax.set_ylim(0, 7.6)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(fontsize=7, loc="upper left")
    fig.tight_layout()
    fig.savefig(FIG / "capacity_sampling.png", dpi=600, bbox_inches="tight", facecolor="white")
    fig.savefig(FIG / "capacity_sampling.pdf", bbox_inches="tight", facecolor="white")
    fig.savefig(FIG / "capacity_sampling.svg", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def create_tables():
    model_rows = [
        ["Continuous LP", "Fractional kg", "Supply; demand; storage; 150-kg edge cap", "Atomicity", "PuLP/CBC"],
        ["Binary baseline", "Whole source", "Source exclusivity", "Storage, demand, vehicle cap", "Exact source-wise"],
        ["Capacity binary", "Whole source", "Exclusivity; shared storage", "Demand and vehicle cap", "PuLP/CBC"],
        ["Capacity-QUBO", "40-kg units", "Exclusivity; exact slack capacity", "Demand and vehicle cap", "Enumeration/QAOA"],
    ]
    with (TAB / "model_assumptions.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["model", "granularity", "enforced_constraints", "omissions", "reference_solver"]); w.writerows(model_rows)
    classical_rows = [
        ["4x4 canonical", "LP fixed", "535", "454.17", "5242.9", "0"],
        ["4x4 canonical", "LP heatwave urgency-only", "535", "492.51", "5242.9", "0"],
        ["Bottleneck", "LP fixed", "100", "10.00", "69.0", "0"],
        ["Bottleneck", "LP heatwave urgency-only", "100", "83.62", "3058.3", "0"],
        ["Pune 12x16 tight heat", "LP fixed", "1325", "1090.57", "8013.8", "0"],
        ["Pune 12x16 tight heat", "Binary capacity", "570", "481.30", "4646.5", "0"],
        ["Delaware 10x10", "LP weather full", "700", "606.99", "6285.3", "0"],
        ["Delaware 10x10", "Binary capacity", "155", "79.90", "2227.3", "0"],
    ]
    with (TAB / "classical_weather.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["scenario", "method", "allocated_kg", "urgency_proxy", "distance_km_kg", "overload_kg"]); w.writerows(classical_rows)
    qaoa_rows = [
        ["1", "42–46 (5)", "200", "10,000", "0.160", "0.014", "7/50,000"],
        ["2", "42 (1 exploratory)", "200", "10,000", "0.780", "0.000", "0/10,000"],
    ]
    with (TAB / "capacity_qaoa.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["depth", "seeds/runs", "evaluation_budget", "shots/run", "encoding_feasible_pct", "ground_state_pct", "ground_state_count"]); w.writerows(qaoa_rows)


def build_doc():
    doc = Document(TEMPLATE)
    for style_name, size in (("Body Text", 9.0), ("Abstract", 8.6), ("Keywords", 8.4),
                             ("Heading 1", 9.5), ("Author", 8.2)):
        style = doc.styles[style_name]
        style.font.name = "Arial"
        style.font.size = Pt(size)
        style.paragraph_format.space_after = Pt(2)
        style.paragraph_format.line_spacing = 1.0
    body = doc._element.body
    for child in list(body):
        if child.tag != qn("w:sectPr"):
            body.remove(child)
    sec = doc.sections[0]
    sec.top_margin = Inches(0.65)
    sec.bottom_margin = Inches(0.6)
    sec.left_margin = Inches(0.7)
    sec.right_margin = Inches(0.7)
    cols = sec._sectPr.find(qn("w:cols"))
    cols.set(qn("w:num"), "1")

    title = doc.add_paragraph("SproutQ: Weather-Aware Surplus Food Redistribution Using Continuous Allocation and Binary Quadratic Optimization", style="paper title")
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    authors = ("Pradnya Narkhede; Pallavi Nikumbh; Pranita Chaudhary; Omkar Nikam; "
               "Atharva Gonde; Dishan Shaikh\nDepartment of Computer Science and Engineering (AI&ML), "
               "Pimpri Chinchwad College of Engineering, Pune, India\n"
               "pradnya.narkhede@pccoepune.org; pallavi.dhade@pccoepune.org; "
               "pranita.chaudhary@pccoepune.org; omkar.nikam3016@gmail.com; "
               "atharvagonde21506@gmail.com; dishanshaikh775@gmail.com")
    p = doc.add_paragraph(authors, style="Author")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Use the template's second section for the IEEE two-column body.
    body_sec = doc.add_section(WD_SECTION_START.CONTINUOUS)
    body_sec.top_margin = Inches(0.65)
    body_sec.bottom_margin = Inches(0.6)
    body_sec.left_margin = Inches(0.7)
    body_sec.right_margin = Inches(0.7)
    cols = body_sec._sectPr.find(qn("w:cols"))
    cols.set(qn("w:num"), "2")
    cols.set(qn("w:space"), "360")

    abstract = ("Surplus-food redistribution requires decisions about divisible quantities, indivisible batches and shared "
                "recipient resources. SproutQ evaluates these alternatives using a weather-informed urgency heuristic, "
                "a continuous linear program, a source-separable atomic baseline and a storage-capacity binary extension. "
                "The contribution is a transparent comparison of model assumptions and a verified small capacity-QUBO, "
                "rather than a new quantum optimization algorithm. Saved evaluations comprise 166 solver executions over "
                "15 instances and 53 instance–weather–oracle cases. In a constructed bottleneck, changing urgency alone "
                "reallocates 100 kg toward highly perishable food while increasing distance-weighted allocation by "
                "2,989.36 kg km; the canonical four-by-four scenario shows no allocation change. A three-by-three "
                "capacity experiment uses nine assignment and four slack qubits. Exhaustive enumeration identifies "
                "11 encoding-valid states among 8,192 states and 10 feasible allocation vectors among 512 possibilities. "
                "Its optimum utility is 33.680657, with 120 kg allocated. Five depth-one QAOA runs produce seven "
                "ground-state observations and 1,128 allocation-feasible observations in 50,000 shots. These findings "
                "distinguish encoding correctness from sampling performance. Weather scores are heuristic priorities, "
                "operational quantities are assumed, and simulator experiments do not establish field effectiveness "
                "or quantum advantage.")
    p = doc.add_paragraph("Abstract—" + abstract, style="Abstract")
    p.paragraph_format.keep_together = True
    doc.add_paragraph("Keywords—food redistribution; linear programming; quadratic optimization; QAOA; weather-informed allocation.", style="Keywords")

    add_heading(doc, "Introduction")
    add_body(doc, "Food allocation decisions depend on what may be divided and which resources are shared. A kilogram-flow model can split a source among recipients; an atomic model cannot. SproutQ makes this distinction explicit and evaluates whether weather-informed priorities change planned allocations under resource scarcity. The work is motivated by food-recovery operations, but the experiments are simulated and use documented semi-synthetic operational quantities.")
    add_body(doc, "The central contribution is an evidence-based formulation comparison: continuous allocation, a source-wise exact baseline, a capacity-coupled binary model, and an independently verified capacity-QUBO. Quantum approximate optimization [1] is used as an existing variational method. The study neither introduces a new QAOA algorithm nor establishes computational advantage. A correct Hamiltonian encoding is necessary but does not imply that a shallow variational circuit returns useful feasible allocations with high probability.")

    add_heading(doc, "Related Work")
    add_body(doc, "Food-waste measurement and coordinated intervention motivate redistribution, but operational allocation requires explicit supply, compatibility, capacity and travel assumptions [2], [3]. Perishable logistics studies emphasize the value of time and responsive handling [4]. These studies do not evaluate the present donor-to-recipient formulation. Classical linear and integer programming provide appropriate references because they solve the same stated feasible sets without sampling noise [5].")
    add_body(doc, "QAOA alternates cost and mixing evolution under classical parameter optimization [1]. Ising and QUBO encodings express discrete objectives and constraints through penalty terms [6]. Benchmark studies show that optimizer settings, initialization and repeated runs can materially affect observed performance [7]. PuLP/CBC supplies the classical implementation used for LP and capacity checks [8]. SproutQ differs from these foundations by comparing divisible and atomic food allocation under a weather heuristic, while keeping the capacity-QUBO as a research-only module.")

    doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(FIG / "architecture.png"), width=Inches(3.25))
    cap = doc.add_paragraph("Fig. 1. System architecture. Shared records, weather provenance and eligibility feed distinct LP, classical binary and research-only capacity-QUBO branches; the continuous LP is not converted into the QUBO.")
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r in cap.runs: r.font.size = Pt(6.5)

    doc.add_page_break()
    add_heading(doc, "Allocation Models and Weather Inputs")
    add_body(doc, "Let i index food sources and j recipient organizations. Supply sᵢ, demand dⱼ and storage bⱼ are measured in kilograms. Eligible pairs E require category compatibility and the implemented expiry gate. Distances Dᵢⱼ are Haversine distances in kilometres, not road travel distances. Recipient priority pⱼ is an assumed operational score. Category-2 scenarios combine public coordinates and weather provenance with frozen synthetic quantities; no inspected public dataset supplied synchronized donation, recipient-capacity and meteorological records [9].")
    add_body(doc, "The weather multiplier is a clipped linear proxy. Temperature T is in degrees Celsius, relative humidity H in percent, rainfall R in millimetres per hour and wind W in kilometres per hour. This is not an implemented Arrhenius or Q10 model and is not calibrated food-safety guidance.")
    for i in (1, 2, 3):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(str(EQ / f"eq_{i:02d}.png"), width=Inches(3.15))
        p.add_run(f"  ({i})")
    add_body(doc, "Here eᵢ is remaining expiry time in hours. Category coefficients are 1.00 for cooked meals, 0.85 for dairy, 0.50 for produce, 0.45 for bakery and 0.10 for canned goods; missing categories use 0.50. Forecasts represent information available at decision time, whereas ERA5 reanalysis is a post-event oracle reference.")
    add_body(doc, "For continuous allocations yᵢⱼ ≥ 0, the weighted objective and constraints are shown in (4)–(5). Supply, compatibility, demand, storage and individual transfer bounds determine the feasible set. All variables are continuous, so this formulation is an LP. The weighted objective is a model score; allocated mass denotes a plan rather than delivery or consumption.")
    for i in (4, 5):
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(str(EQ / f"eq_{i:02d}.png"), width=Inches(3.15)); p.add_run(f"  ({i})")

    add_heading(doc, "Atomic and Capacity-Coupled Formulations")
    add_body(doc, "For atomic allocation xᵢⱼ ∈ {0,1}, the reward and source exclusivity are given by (6)–(7). The separable baseline selects each source's highest positive eligible reward, or leaves the source unassigned. It has no shared recipient-capacity constraint, so its objective is not directly comparable with the LP objective.")
    for i in (6, 7):
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(str(EQ / f"eq_{i:02d}.png"), width=Inches(3.15)); p.add_run(f"  ({i})")
    add_body(doc, "The capacity-aware binary extension adds shared storage in (8), coupling sources that use the same recipient. The implementation retains source exclusivity and storage capacity but omits recipient-demand and vehicle-transfer constraints in this binary branch, as documented by the verification artifact.")
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(EQ / "eq_07.png"), width=Inches(3.15)); p.add_run("  (8)")

    doc.add_page_break()
    add_heading(doc, "Capacity-QUBO and Experimental Configuration")
    add_body(doc, "The research capacity-QUBO uses exactly representable integer mass units qᵢ=sᵢ/Δ and Cⱼ=bⱼ/Δ. The verified instance uses Δ=40 kg, capacities [2,1,1] units, nine assignment variables and four exact-range slack variables. The QUBO is:")
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(EQ / "eq_08.png"), width=Inches(3.15)); p.add_run("  (9)")
    add_body(doc, "Each exclusivity interaction is counted once. Complete slack coverage and positive integer quantities permit repair of an overloaded state by removing an assignment and selecting exact slack. Thus P₁=P₂=27 exceeds max|gᵢⱼ|=21.2873 and was exhaustively verified across 8,192 states; reducing the capacity penalty to 0.5 produces an infeasible ground state. The Ising substitution and retained offset are recorded in (10).")
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(EQ / "eq_09.png"), width=Inches(3.15)); p.add_run("  (10)")
    add_body(doc, "Classical evaluation contains 166 solver executions, not 166 independent datasets: 15 instances and 53 instance–weather–oracle cases. Capacity-QAOA used Qiskit 0.45.3 and Aer 0.13.3, AerSimulator statevector, COBYLA with maxiter=200 and 10,000 shots per run. Five p=1 runs used seeds 42–46; one p=2 run with seed 42 is exploratory. Solutions were decoded from sampled bitstrings and validated against exclusivity, slack balance and utility. The historical 15-qubit campaign used a different separable model and support-based extraction and is not pooled with this experiment.")

    add_table(doc, "TABLE I. MODEL ASSUMPTIONS", ["Model", "Decision", "Enforced", "Omitted", "Reference"], [
        ["LP", "Fractional kg", "Supply, demand, storage, 150-kg edge", "Atomicity", "PuLP/CBC"],
        ["Binary base", "Whole source", "Source exclusivity", "Storage, demand, vehicle", "Exact"],
        ["Binary cap.", "Whole source", "Exclusivity, shared storage", "Demand, vehicle", "PuLP/CBC"],
        ["Capacity-QUBO", "40-kg units", "Exclusivity, exact slack", "Demand, vehicle", "Enum/QAOA"],
    ], "LP = linear program; QUBO = quadratic unconstrained binary optimization. Objective scales differ between LP mass flows and atomic rewards.")

    doc.add_page_break()
    add_heading(doc, "Results")
    add_body(doc, "Table II reports matched representative cases. In the canonical four-by-four case, changing urgency alone changes the heuristic proxy but not the allocation. In the constructed bottleneck, urgency reallocates 100 kg toward highly perishable food without changing total mass, while distance-weighted allocation increases by 2,989.36 kg km. Tight capacity produces larger allocation differences between fractional and whole-source models.")
    add_table(doc, "TABLE II. CLASSICAL AND WEATHER EVALUATION", ["Scenario", "Method", "kg", "Urgency proxy", "km·kg", "Overload"], [
        ["4×4 canonical", "LP fixed", "535", "454.17", "5242.9", "0"],
        ["4×4 canonical", "LP heat urgency", "535", "492.51", "5242.9", "0"],
        ["Bottleneck", "LP fixed", "100", "10.00", "69.0", "0"],
        ["Bottleneck", "LP heat urgency", "100", "83.62", "3058.3", "0"],
        ["Pune 12×16 tight", "LP fixed", "1325", "1090.57", "8013.8", "0"],
        ["Pune 12×16 tight", "Binary capacity", "570", "481.30", "4646.5", "0"],
        ["Delaware 10×10", "LP weather full", "700", "606.99", "6285.3", "0"],
        ["Delaware 10×10", "Binary capacity", "155", "79.90", "2227.3", "0"],
    ], "The urgency-weighted mass is a heuristic proxy, not measured spoilage, emissions or completed delivery. Oracle rows use post-event ERA5 and are not forecasts.")

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(FIG / "weather_pairs.png"), width=Inches(3.25))
    cap = doc.add_paragraph("Fig. 2. Paired urgency-only comparisons. The canonical case is a no-effect control; the constructed bottleneck shows a 100-kg shift and transport trade-off.")
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r in cap.runs: r.font.size = Pt(6.5)

    doc.add_page_break()
    add_body(doc, "Exhaustive enumeration finds 11 encoding-valid 13-bit states among 8,192 and 10 unique feasible allocation vectors among 512 assignment vectors. The exact ground state has utility 33.680657 and allocates 120 kg, matching CBC. Table III separates encoding feasibility, allocation feasibility and ground-state observations.")
    add_table(doc, "TABLE III. CAPACITY-QAOA CONFIGURATION AND RESULTS", ["Depth", "Runs", "Eval budget", "Shots/run", "Encoding-feasible", "Ground state", "Count"], [
        ["p=1", "Seeds 42–46 (5)", "≤200", "10,000", "0.160% (80/50k)", "0.014% (7/50k)", "7/50,000"],
        ["p=2", "Seed 42 (1)", "≤200", "10,000", "0.780% (78/10k)", "0/10,000*", "0"],
    ], "*Zero observed shots are finite-sample outcomes; exact statevector probability is nonzero. One p=2 run cannot establish a depth trend.")

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(FIG / "capacity_sampling.png"), width=Inches(3.25))
    cap = doc.add_paragraph("Fig. 3. Capacity-QAOA sampling frequencies. Points are grouped by depth and seed; no line connects unrelated runs. Rare ground-state events are shown separately from allocation-feasible outcomes.")
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r in cap.runs: r.font.size = Pt(6.5)

    doc.add_page_break()
    add_heading(doc, "Discussion, Limitations and Conclusion")
    add_body(doc, "Weather urgency changes allocations when recipient capacity or source competition binds, but can leave a non-binding canonical allocation unchanged. The constructed bottleneck illustrates a prioritization–distance trade-off rather than measured waste avoidance. Shared storage changes the atomic solution because sources compete for recipient capacity; the separable binary baseline can overload recipients, whereas the capacity-constrained classical solver removes that overload at the cost of lower shipped mass in tight cases.")
    add_body(doc, "The capacity-QUBO demonstrates exact encoding and classical equivalence, not quantum advantage. Correct encoding does not ensure strong shallow-QAOA sampling: among 50,000 p=1 shots, only 80 were encoding-feasible and seven were ground-state observations. The historical 15-qubit campaign is reported separately because it used a separable model and support-based extraction; its extracted optimum hits are not sampling probabilities.")
    add_body(doc, "The weather score is heuristic, quantities and priorities are assumed, Haversine distance omits road routing, and the binary capacity branch omits recipient-demand and vehicle constraints. No field deployment, avoided waste, methane reduction or quantum speedup was measured. Future work requires matched operational donation and recipient records, calibrated perishability data, routing constraints, and repeated capacity-QAOA experiments with complete distributions. The supported conclusion is that explicit model semantics and provenance are essential when comparing divisible, atomic and capacity-coupled allocation.")

    add_heading(doc, "REFERENCES")
    refs = [
        "[1] E. Farhi, J. Goldstone, and S. Gutmann, “A Quantum Approximate Optimization Algorithm,” arXiv:1411.4028, 2014.",
        "[2] United Nations Environment Programme, “Food Waste Index Report 2024,” Nairobi, Kenya, 2024.",
        "[3] U.S. Environmental Protection Agency, “Food Recovery Hierarchy,” Washington, DC, 2023.",
        "[4] J. Blackburn and G. Scudder, “Supply chain strategies for perishable products,” Production and Operations Management, vol. 8, no. 1, pp. 1–17, 1999.",
        "[5] G. B. Dantzig, Linear Programming and Extensions. Princeton, NJ, USA: Princeton Univ. Press, 1963.",
        "[6] A. Lucas, “Ising formulations of many NP problems,” Frontiers in Physics, vol. 2, art. 5, 2014, doi: 10.3389/fphy.2014.00005.",
        "[7] H. Zhou, N. Z. R. Wang, and L. Wang, “Quantum approximate optimization algorithm: Performance, mechanism, and implementation,” Phys. Rev. A, vol. 102, 2020.",
        "[8] S. Mitchell, M. O’Sullivan, and I. Dunning, “PuLP: A linear programming toolkit for Python,” 2011.",
        "[9] Open-Meteo, “Historical weather API,” 2026. [Online]. Available: https://open-meteo.com/",
    ]
    for ref in refs:
        p = doc.add_paragraph(ref, style="Body Text")
        p.paragraph_format.left_indent = Inches(0.12)
        p.paragraph_format.first_line_indent = Inches(-0.12)
        for r in p.runs: r.font.size = Pt(6.5)

    candidate_docx = OUT / "SproutQ_Submission_Candidate.docx"
    doc.save(candidate_docx)
    return candidate_docx


def export_pdf(docx_path):
    import win32com.client
    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    document = word.Documents.Open(str(docx_path))
    pdf_path = docx_path.with_suffix(".pdf")
    document.ExportAsFixedFormat(str(pdf_path), 17)
    pages = document.ComputeStatistics(2)
    document.Close(False)
    word.Quit()
    return pdf_path, int(pages)


def main():
    create_assets()
    create_tables()
    docx_path = build_doc()
    pdf_path, pages = export_pdf(docx_path)
    (OUT / "page_count.txt").write_text(str(pages), encoding="utf-8")
    print(json.dumps({"docx": str(docx_path), "pdf": str(pdf_path), "pages": pages}))


if __name__ == "__main__":
    main()
