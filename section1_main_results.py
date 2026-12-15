r"""## 1. Main results with ribbons (R = 5, poorest hit hardest)
"""

from model import PledgeReviewModel
from plotting import *

results = load_results()

years = np.arange(1, 101)
main = {th: PledgeReviewModel(R=5, damage="gradient").summarize(th, runs=RUNS, seed=1) for th in THETAS}
m5 = PledgeReviewModel(R=5, damage="gradient")

fig, axs = plt.subplots(2, 3, figsize=(11, 5.4), sharex=True, sharey="row")
xA, xC = main[1.0]["xA"], main[1.0]["xC"]
for j, th in enumerate(THETAS):
    ax = axs[0, j]
    ribbon(ax, years, main[th]["x"], TH_COL[th], "mean", lo=0, hi=1)
    ax.axhline(xA, color=INK2, ls="--", lw=1); ax.text(99, xA + 0.004, "Anarchy", ha="right", va="bottom", color=INK2, fontsize=8)
    ax.axhline(xC, color=INK2, ls=":", lw=1); ax.text(99, xC - 0.004, "Cooperation", ha="right", va="top", color=INK2, fontsize=8)
    ax.set(title=f"({'abc'[j]}) Emissions, {TH_LAB[th]}", xlim=(1, 100), ylim=(0.70, 1.01))
    ax = axs[1, j]
    ribbon(ax, years, main[th]["keep"], TH_COL[th], "mean", lo=0, hi=1)
    ax.axhline(0.5, color=INK2, ls="--", lw=1); ax.text(99, 0.52, "collapse (50%)", ha="right", color=INK2, fontsize=8)
    ax.set(title=f"({'def'[j]}) Pledge kept, {TH_LAB[th]}", xlabel="Year", xlim=(1, 100), ylim=(0, 1.02))
axs[0, 0].set_ylabel("Emissions (share of no-cut level)")
axs[1, 0].set_ylabel("Share keeping pledge")
fig.legend([Line2D([], [], color=INK2, lw=2), Patch(color=INK2, alpha=0.25)], ["mean of 50 runs", "±1 SD across runs"],
           loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.04))
fig.tight_layout()
fig.savefig(f"{FIG}/fig1_main_ribbons.pdf"); fig.savefig(f"{FIG}/fig1_main_ribbons.png")
plt.close(fig)

# Welfare gain G by inequality, for both damage profiles (bars = mean, whiskers = ±1 SD)
fig, axs = plt.subplots(1, 2, figsize=(9, 3.2), sharey=True)
Gtab = {}
w = 0.26
for ax, dmg in zip(axs, ["gradient", "equal"]):
    for k, th in enumerate(THETAS):
        means, sds = [], []
        for R in RS:
            G = PledgeReviewModel(R=R, damage=dmg).summarize(th, runs=RUNS, seed=1)["G"]
            means.append(G.mean()); sds.append(G.std())
            Gtab[(dmg, th, R)] = (G.mean(), G.std(), np.percentile(G, 10), np.percentile(G, 90))
        xs = np.arange(3) + (k - 1) * w
        ax.bar(xs, means, width=w - 0.03, color=TH_COL[th], label=TH_LAB[th])
        means, sds = np.array(means), np.array(sds)
        yerr = [np.minimum(sds, means), np.minimum(sds, 1 - means)]      # clip whiskers to [0, 1]
        ax.errorbar(xs, means, yerr=yerr, fmt="none", ecolor=INK, elinewidth=1, capsize=2.5)
    ax.set_xticks(range(3), [f"R = {R}" for R in RS]); ax.grid(axis="x", visible=False)
    ax.set(title="(a) Poorest hit hardest" if dmg == "gradient" else "(b) Equal damage", ylim=(0, 1.15))
axs[0].set_ylabel("Welfare gain G (mean ± 1 SD)")
h, l = axs[0].get_legend_handles_labels()
fig.legend(h, l, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.07))
fig.tight_layout()
fig.savefig(f"{FIG}/fig2_welfare_bars.pdf"); fig.savefig(f"{FIG}/fig2_welfare_bars.png")
plt.close(fig)

results["main"] = {str(th): {
    "x100_mean": float(main[th]["x"][:, -1].mean()), "x100_sd": float(main[th]["x"][:, -1].std()),
    "keep100_mean": float(main[th]["keep"][:, -1].mean()), "keep100_sd": float(main[th]["keep"][:, -1].std()),
    "year_mean_keep_below_half": int(np.argmax(main[th]["keep"].mean(0) < 0.5) + 1) if (main[th]["keep"].mean(0) < 0.5).any() else None,
    "p_collapse": float(main[th]["collapsed"].mean()),
    "median_collapse_year": float(np.nanmedian(main[th]["collapse_year"])) if main[th]["collapsed"].any() else None,
    "x_peak_sd": float(main[th]["x"].std(0).max()), "keep_peak_sd": float(main[th]["keep"].std(0).max()),
} for th in THETAS}
results["xA_R5"], results["xC_R5"] = float(xA), float(xC)
results["G"] = {f"{d}|{th}|{R}": [float(v) for v in Gtab[(d, th, R)]] for d in ["gradient", "equal"] for th in THETAS for R in RS}
print(json.dumps(results["main"], indent=1))
print({k: [round(v, 3) for v in val] for k, val in results["G"].items()})

save_results(results)
