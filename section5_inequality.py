r"""## 5. Future work 2 — why inequality R changes G
Inequality changes each country's temptation τ_i (≈ (1 − r_i)², where r_i ∝ v_i·Y_i is how much
of the climate damage the country internalises on its own). Small, lightly damaged emitters have τ close
to 1 and tolerate the fewest cheaters. At θ = 0.9 a country with τ > 0.936 tolerates only 2 cheaters
instead of 3; the more such countries there are, the easier a cascade starts.

Test: (a) G against R on a fine grid, (b) the three highest τ against R, and (c) a counterfactual
where every country gets the same (average) τ — if τ heterogeneity is the channel, the R effect vanishes.
"""

from model import PledgeReviewModel
from plotting import *

results = load_results()

R_grid = np.array([1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20])
TH = 0.9
tau_cut = (1 - 3 / 19) / TH          # τ above this -> tolerates only 2 cheaters at θ = 0.9
ineq = {}
for dmg in ["gradient", "equal"]:
    G_list, G_cf, top3, n_fragile, first_def = [], [], [], [], []
    for R in R_grid:
        m = PledgeReviewModel(R=R, damage=dmg)
        G_list.append(m.summarize(TH, runs=SWEEP_RUNS, seed=11)["G"])
        top3.append(np.sort(m.tau)[::-1][:3]); n_fragile.append(int((m.tolerated_cheaters(TH) <= 2).sum()))
        first_def.append(int(np.argmax(m.tau)) + 1)
        m_cf = PledgeReviewModel(R=R, damage=dmg)
        m_cf.tau = np.full(m_cf.N, m_cf.tau.mean())          # counterfactual: same temptation for all
        G_cf.append(m_cf.summarize(TH, runs=SWEEP_RUNS, seed=11)["G"])
    ineq[dmg] = dict(G=np.array(G_list), G_cf=np.array(G_cf), top3=np.array(top3), n_fragile=n_fragile, first=first_def)

DMG_COL = {"gradient": "#257de0", "equal": "#f47230"}
DMG_LAB = {"gradient": "poorest hit hardest", "equal": "equal damage"}
fig, axs = plt.subplots(1, 3, figsize=(11, 3.4))
for dmg in ["gradient", "equal"]:
    d = ineq[dmg]
    ribbon(axs[0], R_grid, d["G"].T, DMG_COL[dmg], DMG_LAB[dmg], lo=0, hi=1, marker="o", ms=3, alpha=0.15)
    axs[1].plot(R_grid, d["top3"][:, 0], color=DMG_COL[dmg], marker="o", ms=3, label=f"highest τ, {DMG_LAB[dmg]}")
    axs[1].plot(R_grid, d["top3"][:, 2], color=DMG_COL[dmg], ls=":", lw=1.5, label=f"3rd-highest τ, {DMG_LAB[dmg]}")
    ribbon(axs[2], R_grid, d["G_cf"].T, DMG_COL[dmg], DMG_LAB[dmg], lo=0, hi=1, marker="o", ms=3, alpha=0.15)
axs[1].axhline(tau_cut, color=INK2, ls="--", lw=1)
axs[1].text(20, tau_cut - 0.0025, "above line: tolerates only\n2 cheaters at θ = 0.9", ha="right", va="top", fontsize=6.5, color=INK2)
axs[0].set(title="(a) G at θ = 0.9 (mean ± 1 SD)", xlabel="Inequality R", ylabel="Welfare gain G", ylim=(0, 1.15))
axs[1].set(title="(b) Most tempted countries", xlabel="Inequality R", ylabel="Temptation τ", ylim=(0.90, 1.0))
axs[2].set(title="(c) Same τ for everyone (counterfactual)", xlabel="Inequality R", ylabel="Welfare gain G", ylim=(0, 1.15))
axs[0].legend(loc="lower left"); axs[1].legend(loc="upper center", fontsize=6.5, ncol=2, bbox_to_anchor=(0.5, -0.22))
axs[2].text(10.5, 0.55, "both damage profiles give\nidentical results (lines overlap)", ha="center", fontsize=7.5, color=INK2)
fig.tight_layout()
fig.savefig(f"{FIG}/fig7_inequality.pdf"); fig.savefig(f"{FIG}/fig7_inequality.png")
plt.close(fig)

all_G = np.concatenate([ineq[d]["G"].mean(1) for d in ineq])
all_t1 = np.concatenate([ineq[d]["top3"][:, 0] for d in ineq])
all_nf = np.concatenate([ineq[d]["n_fragile"] for d in ineq])
results["ineq"] = {d: {"R": R_grid.tolist(), "G": ineq[d]["G"].mean(1).round(3).tolist(), "G_sd": ineq[d]["G"].std(1).round(3).tolist(),
                       "G_cf": ineq[d]["G_cf"].mean(1).round(3).tolist(), "tau1": ineq[d]["top3"][:, 0].round(3).tolist(),
                       "tau3": ineq[d]["top3"][:, 2].round(3).tolist(), "n_fragile": ineq[d]["n_fragile"], "first": ineq[d]["first"]} for d in ineq}
results["ineq_corr"] = {"tau_max": float(np.corrcoef(all_t1, all_G)[0, 1]), "n_fragile": float(np.corrcoef(all_nf, all_G)[0, 1])}
results["tau_cut"] = tau_cut
print(json.dumps(results["ineq"], indent=1)); print(results["ineq_corr"])

save_results(results)
