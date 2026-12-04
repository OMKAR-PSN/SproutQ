"""Logical baseline illustration only; not a transpiled circuit or capacity ansatz."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

P=Path(__file__).resolve().parent.parent/'supplementary'
P.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Serif','svg.fonttype':'none'})
fig,ax=plt.subplots(figsize=(7.2,2.5))
ax.set_xlim(0,10);ax.set_ylim(-.2,3.3);ax.axis('off')
ys=[2.7,1.8,.45]
for y,label in zip(ys,['$q_0$','$q_1$','$q_{14}$']):
    ax.text(.15,y,label,ha='left',va='center',fontsize=11)
    ax.plot([.7,9.65],[y,y],color='black',lw=.8,zorder=0)
    ax.add_patch(Rectangle((.85,y-.23),.55,.46,facecolor='white',edgecolor='black'))
    ax.text(1.125,y,'H',ha='center',va='center',fontsize=11)
    ax.add_patch(Rectangle((9,y-.23),.55,.46,facecolor='white',edgecolor='black'))
    ax.text(9.275,y,'M',ha='center',va='center',fontsize=10)
ax.text(.35,1.1,r'$\vdots$',ha='center',fontsize=18)
for x,label in [(2,r'$U_C(\gamma_1)$'),(3.7,r'$U_B(\beta_1)$'),(5.4,r'$U_C(\gamma_2)$'),(7.1,r'$U_B(\beta_2)$')]:
    ax.add_patch(Rectangle((x,.08),1.3,2.95,facecolor='white',edgecolor='black',lw=1))
    ax.text(x+.65,1.55,label,ha='center',va='center',fontsize=12)
fig.text(.5,.02,'15-qubit BASELINE schematic • p = 2 • omitted wires indicated by ellipsis',ha='center',fontsize=10)
for ext in ('svg','pdf','png'):
    fig.savefig(P/f'baseline_15q_p2_schematic.{ext}',dpi=600,bbox_inches='tight',pad_inches=.06,facecolor='white')
plt.close(fig)
