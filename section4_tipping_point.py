r"""## 4. Future work 1 — the tipping point between θ = 0.9 and θ = 1
41 values of θ, 200 runs each, same random numbers for every θ (common random numbers),
for both damage profiles and all three inequality levels.

Two thresholds are reported:
* **θ\*** (simulated): the strictest θ at which fewer than half of the runs collapse by year 100.
* **θ_tip** (analytic): the cascade cliff. Country i tolerates d_i = ⌊(N−1)(1 − θτ_i)⌋ cheaters.
  Once the three most tempted countries all tolerate only one cheater, two simultaneous mistakes
  trigger a domino chain (2 cheaters → 3 → 4 …). This happens when θ > (N−3) / ((N−1) τ₍₃₎),
  where τ₍₃₎ is the third-highest temptation.
"""

from model import PledgeReviewModel
from plotting import *

results = load_results()

theta_grid = np.round(np.linspace(0.90, 1.00, 41), 4)

def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z**2 / n
    c = (p + z**2 / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / d
    return c - h, c + h

sweep = {}
for dmg in ["gradient", "equal"]:
    for R in RS:
        m = PledgeReviewModel(R=R, damage=dmg)
        G, pc, cyq = [], [], []
        for th in theta_grid:
            res = m.summarize(th, runs=SWEEP_RUNS, seed=7)
            G.append(res["G"]); pc.append(res["collapsed"].mean())
            cy = res["collapse_year"][~np.isnan(res["collapse_year"])]
            cyq.append(np.percentile(cy, [25, 50, 75]) if cy.size >= 5 else [np.nan] * 3)
        G, pc, cyq = np.array(G), np.array(pc), np.array(cyq)
        ok = theta_grid[pc < 0.5]
        tau_sorted = np.sort(m.tau)[::-1]
        theta_tip = (m.N - 3) / ((m.N - 1) * tau_sorted[2])
        dG = G.mean(1)[:-1] - G.mean(1)[1:]
        k = int(np.argmax(dG))
        sweep[(dmg, R)] = dict(G=G, pc=pc, cyq=cyq, theta_star=float(ok.max()) if ok.size else None,
                               theta_tip=float(theta_tip), tau3=float(tau_sorted[2]),
                               biggest_drop=(float(theta_grid[k]), float(theta_grid[k + 1]), float(dG[k])))

# Figure: G vs θ with ±1 SD ribbon, one panel per (damage, R)
fig, axs = plt.subplots(2, 3, figsize=(11, 5.4), sharex=True, sharey=True)
for row, dmg in enumerate(["gradient", "equal"]):
    for j, R in enumerate(RS):
        s, ax = sweep[(dmg, R)], axs[row, j]
        ribbon(ax, theta_grid, s["G"].T, R_COL[5], "mean G", lo=0, hi=1, alpha=0.2)
        if s["theta_star"] is not None:
            ax.axvline(s["theta_star"], color=INK, ls="--", lw=1)
        if s["theta_tip"] <= 1.0:
            ax.axvline(s["theta_tip"], color="#ec4647", ls=":", lw=1.5)
        name = "poorest hit hardest" if dmg == "gradient" else "equal damage"
        ax.set(title=f"({'abcdef'[3 * row + j]}) R = {R}, {name}", xlim=(0.9, 1.0))
        if row == 1: ax.set_xlabel("Forgiveness θ (lower = more forgiving)")
    axs[row, 0].set_ylabel("Welfare gain G")
fig.legend([Line2D([], [], color=R_COL[5], lw=2), Patch(color=R_COL[5], alpha=0.25),
            Line2D([], [], color=INK, ls="--", lw=1), Line2D([], [], color="#ec4647", ls=":", lw=1.5)],
           ["mean G (200 runs)", "±1 SD", "θ* (strictest θ with < 50% collapse)", "θ_tip (cascade cliff, analytic)"],
           loc="upper center", ncol=4, bbox_to_anchor=(0.5, 1.04), fontsize=8)
fig.tight_layout()
fig.savefig(f"{FIG}/fig5_tipping_G.pdf"); fig.savefig(f"{FIG}/fig5_tipping_G.png")
plt.close(fig)

# Figure: how often and how fast the deal falls apart
fig, axs = plt.subplots(2, 2, figsize=(9, 5.4), sharex=True)
for row, dmg in enumerate(["gradient", "equal"]):
    for R in RS:
        s = sweep[(dmg, R)]
        lo, hi = wilson(s["pc"] * SWEEP_RUNS, SWEEP_RUNS)
        axs[row, 0].fill_between(theta_grid, lo, hi, color=R_COL[R], alpha=0.2, lw=0)
        axs[row, 0].plot(theta_grid, s["pc"], color=R_COL[R], label=f"R = {R}")
        axs[row, 1].fill_between(theta_grid, s["cyq"][:, 0], s["cyq"][:, 2], color=R_COL[R], alpha=0.2, lw=0)
        axs[row, 1].plot(theta_grid, s["cyq"][:, 1], color=R_COL[R], label=f"R = {R}")
    name = "poorest hit hardest" if dmg == "gradient" else "equal damage"
    axs[row, 0].axhline(0.5, color=INK2, ls="--", lw=1)
    axs[row, 0].set(title=f"({'ac'[row]}) How often it collapses — {name}", ylabel="P(collapse by year 100)", ylim=(-0.02, 1.02))
    axs[row, 1].set(title=f"({'bd'[row]}) How fast — {name}", ylabel="Collapse year (median, IQR)", ylim=(0, 100))
for ax in axs[1]: ax.set_xlabel("Forgiveness θ (lower = more forgiving)")
axs[0, 0].legend(loc="lower right")
fig.text(0.01, -0.02, "Ribbons: 95% Wilson interval (left), 25th–75th percentile of collapse year among collapsed runs (right).", fontsize=7.5, color=INK2)
fig.tight_layout()
fig.savefig(f"{FIG}/fig6_tipping_collapse.pdf"); fig.savefig(f"{FIG}/fig6_tipping_collapse.png")
plt.close(fig)

results["sweep"] = {f"{d}|{R}": {"theta_star": s["theta_star"], "theta_tip": s["theta_tip"], "tau3": s["tau3"],
                                 "biggest_drop": s["biggest_drop"],
                                 "G_at": {str(t): [float(s["G"][i].mean()), float(s["G"][i].std())] for i, t in enumerate(theta_grid) if t in (0.9, 0.925, 0.95, 0.975, 1.0)},
                                 "pc_at": {str(t): float(s["pc"][i]) for i, t in enumerate(theta_grid) if t in (0.9, 0.925, 0.95, 0.975, 1.0)},
                                 "cy_at": {str(t): float(s["cyq"][i, 1]) for i, t in enumerate(theta_grid) if t in (0.9, 0.925, 0.95, 0.975, 1.0)}}
                    for (d, R), s in sweep.items()}
for k, v in results["sweep"].items():
    print(k, "θ* =", v["theta_star"], " θ_tip = %.4f" % v["theta_tip"], " biggest G drop", v["biggest_drop"])

save_results(results)
