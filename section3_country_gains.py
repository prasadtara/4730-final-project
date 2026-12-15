r"""## 3. Who gains? Per-country payoff vs. Anarchy, with ribbons
"""

from model import PledgeReviewModel
from plotting import *

results = load_results()

fig, axs = plt.subplots(1, 3, figsize=(11, 3.3), sharey=True)
gain_summary = {}
for ax, R in zip(axs, RS):
    m = PledgeReviewModel(R=R, damage="gradient")
    cidx = np.arange(1, m.N + 1)
    ax.axhline(0, color=INK2, ls="--", lw=1, label="Anarchy")
    for th in THETAS:
        res = m.summarize(th, runs=RUNS, seed=1)
        ribbon(ax, cidx, res["gain"], TH_COL[th], f"Pledge & Review, {TH_LAB[th]}", marker="o", ms=3)
        gain_summary[f"{th}|{R}"] = {"poorest": float(res["gain"][:, 0].mean()), "richest": float(res["gain"][:, -1].mean()),
                                     "n_better_off": int((res["gain"].mean(0) > 0).sum())}
    ax.plot(cidx, res["gain_coop"], color=INK, ls=":", lw=1.5, label="Cooperation")
    gain_summary[f"coop|{R}"] = {"poorest": float(res["gain_coop"][0]), "richest": float(res["gain_coop"][-1])}
    ax.set_xticks([1, 5, 10, 15, 20])
    ax.set(title=f"R = {R}", xlabel="Country (1 = poorest, 20 = richest)" if R > 1 else "Country (1 = most hard-hit, 20 = least)", xlim=(0.5, 20.5))
axs[0].set_ylabel("Gain vs. Anarchy (% of own wealth / year)")
h, l = axs[0].get_legend_handles_labels()
fig.legend(h, l, loc="upper center", ncol=5, bbox_to_anchor=(0.5, 1.08), fontsize=8)
fig.tight_layout()
fig.savefig(f"{FIG}/fig4_country_gains.pdf"); fig.savefig(f"{FIG}/fig4_country_gains.png")
plt.close(fig)
results["gains"] = gain_summary
print(json.dumps(gain_summary, indent=1))

save_results(results)
