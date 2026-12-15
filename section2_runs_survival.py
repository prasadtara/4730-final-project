r"""## 2. Why the ribbons are so wide: individual runs and survival curves
The average path mixes runs where the deal holds with runs where it has already collapsed.
"""

from model import PledgeReviewModel
from plotting import *

results = load_results()

years = np.arange(1, 101)
main = {th: PledgeReviewModel(R=5, damage="gradient").summarize(th, runs=RUNS, seed=1) for th in THETAS}

fig, axs = plt.subplots(1, 2, figsize=(9, 3.2))
ax = axs[0]
rk = main[0.95]["keep"]
for r in range(RUNS):
    ax.plot(years, rk[r], color=TH_COL[0.95], lw=0.6, alpha=0.35)
ax.plot(years, rk.mean(0), color=INK, lw=2, label="mean of 50 runs")
ax.axhline(0.5, color=INK2, ls="--", lw=1)
ax.set(title="(a) θ = 0.95: each of the 50 runs", xlabel="Year", ylabel="Share keeping pledge", xlim=(1, 100), ylim=(0, 1.02))
ax.legend(loc="lower left")
ax = axs[1]
for th in THETAS:
    cy = main[th]["collapse_year"]
    surv = [(np.nan_to_num(cy, nan=np.inf) > t).mean() for t in years]
    ax.step(years, surv, where="post", color=TH_COL[th], label=TH_LAB[th])
ax.set(title="(b) Share of runs where the deal still stands", xlabel="Year", ylabel="Runs not yet collapsed", xlim=(1, 100), ylim=(0, 1.02))
ax.legend(loc="center right")
fig.tight_layout()
fig.savefig(f"{FIG}/fig3_runs_survival.pdf"); fig.savefig(f"{FIG}/fig3_runs_survival.png")
plt.close(fig)
