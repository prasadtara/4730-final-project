r"""## 7. Validation, a worked example, and robustness to the mistake rate
Checks that the solver, the cooperative cut, the tolerance formula and the simulation agree with the theory; limiting cases (ε = 0, θ = 0); price of anarchy on social cost; a year-by-year trace of one typical run (θ = 1); and the main setting at ε ∈ {0.01, 0.02, 0.05}. Results are added to `results.json` under `"validation"`.
"""

from model import PledgeReviewModel
from plotting import *

results = load_results()

# ===== Section 7: validation, a worked example, and robustness (new cell) =====
import numpy as np, json

val = {}
SETTINGS = [(d, R) for d in ["gradient", "equal"] for R in [1, 5, 20]]

# (1) Nash solver: fixed point, matches the closed form, and is unique from any start
m = PledgeReviewModel(R=1, damage="equal")
c = 2 * m.v[0] * m.delta * m.s[0] / m.kappa
val["nash_closed_form_err"] = float(np.abs(m.a_nash - c / (1 + c)).max())
rng = np.random.default_rng(123)
worst_fp, worst_start = 0.0, 0.0
for d, R in SETTINGS:
    m = PledgeReviewModel(R=R, damage=d)
    worst_fp = max(worst_fp, float(np.abs(m.best_response(m.a_nash) - m.a_nash).max()))
    for _ in range(20):
        a = rng.random(m.N)
        for _ in range(500):
            a = m.best_response(a)
        worst_start = max(worst_start, float(np.abs(a - m.a_nash).max()))
val["nash_fixed_point_err"], val["nash_random_start_err"] = worst_fp, worst_start

# (2) Cooperative cut maximises world payoff: 2000 random perturbations never do better
worst = -np.inf
for d, R in SETTINGS:
    m = PledgeReviewModel(R=R, damage=d)
    W0 = m.payoff(m.a_coop).sum()
    P = np.clip(m.a_coop + rng.normal(0, 0.02, (2000, m.N)), 0, 1)
    worst = max(worst, float((m.payoff(P).sum(axis=1) - W0).max()))
val["coop_best_perturbation_gain"] = worst      # should be <= 0

# (3) Temptation approximation tau ~ (1 - r)^2
err = 0.0
for d, R in SETTINGS:
    m = PledgeReviewModel(R=R, damage=d)
    r = m.v * m.Y / (m.v * m.Y).sum()
    err = max(err, float(np.abs((1 - r) ** 2 - m.tau).max()))
val["tau_approx_max_err"] = err

# (4) Tolerance formula (Eq. 5) gives exactly the same decisions as the rule in run_pledge
mismatch = 0
for d, R in SETTINGS:
    m = PledgeReviewModel(R=R, damage=d)
    for th in np.round(np.linspace(0.9, 1.0, 41), 4):
        dtol = m.tolerated_cheaters(th)
        for k in range(m.N):                       # k = cheaters among the other N-1
            rho = (m.N - 1 - k) / (m.N - 1)
            mismatch += int(((rho >= th * m.tau - 1e-12) != (k <= dtol)).sum())
val["tolerance_rule_mismatches"] = mismatch

# (5) Limiting cases of the simulation
g_eps0, g_theta0, pc_theta0 = [], [], []
GminPR, GmaxPR = np.inf, -np.inf
for d, R in SETTINGS:
    m0 = PledgeReviewModel(R=R, damage=d, eps=0.0)
    for th in [0.9, 0.95, 1.0]:
        g_eps0.append(m0.summarize(th, runs=20, seed=5)["G"])
    m = PledgeReviewModel(R=R, damage=d)
    r0 = m.summarize(0.0, runs=200, seed=5)
    g_theta0.append(r0["G"]); pc_theta0.append(r0["collapsed"].mean())
    for th in [0.9, 0.95, 1.0]:
        G = m.summarize(th, runs=200, seed=5)["G"]
        GminPR, GmaxPR = min(GminPR, G.min()), max(GmaxPR, G.max())
g_eps0 = np.concatenate(g_eps0)
val["eps0_G_min"], val["eps0_G_max"] = float(g_eps0.min()), float(g_eps0.max())
val["theta0_G_mean"] = float(np.concatenate(g_theta0).mean())
val["theta0_p_collapse"] = float(np.max(pc_theta0))
val["G_range_all_runs"] = [float(GminPR), float(GmaxPR)]   # 0 <= G <= 1 means W_A <= W_PR <= W_C

# (6) Price of anarchy on social cost (cost of cutting + climate damage)
poa = {}
for d, R in SETTINGS:
    m = PledgeReviewModel(R=R, damage=d)
    LN = (m.Y - m.payoff(m.a_nash)).sum(); LC = (m.Y - m.payoff(m.a_coop)).sum()
    poa[f"{d}|{R}"] = float(LN / LC)
val["poa_social_cost"] = poa

# (7) Worked example: gradient damage, R = 5, theta = 1 (seed 1): a typical run, i.e. the
#     first run whose collapse year equals the median collapse year
m = PledgeReviewModel(R=5, damage="gradient")
th = 1.0
rng_ex = np.random.default_rng(1)
N, T, runs = m.N, m.T, 50
kept = np.ones((runs, N), bool); trace_cheat, trace_mist = [], []
for t in range(T):
    intend = np.ones((runs, N), bool) if t == 0 else \
        ((kept.sum(1, keepdims=True) - kept) / (N - 1) >= th * m.tau - 1e-12)
    mistake = rng_ex.random((runs, N)) < m.eps
    kept = intend ^ mistake
    trace_cheat.append(~kept); trace_mist.append(mistake)
cheat = np.array(trace_cheat); mist = np.array(trace_mist)        # (T, runs, N)
res_ex = m.summarize(th, runs=runs, seed=1)
med = np.nanmedian(res_ex["collapse_year"])
r_ex = int(np.argmax(res_ex["collapse_year"] == med))
cy = int(res_ex["collapse_year"][r_ex])
lo = 0
val["example"] = {"theta": th, "run": r_ex, "collapse_year": cy,
                  "tolerance": m.tolerated_cheaters(th).tolist(), "tau": m.tau.round(3).tolist(),
                  "years": [{"year": t + 1, "n_cheat": int(cheat[t, r_ex].sum()),
                             "cheaters": (np.where(cheat[t, r_ex])[0] + 1).tolist(),
                             "mistakes": (np.where(mist[t, r_ex])[0] + 1).tolist()}
                            for t in range(lo, min(T, cy + 2))]}

# (8) Robustness to the mistake rate (gradient damage, R = 5, 200 runs)
rob = {}
for eps in [0.01, 0.02, 0.05]:
    m = PledgeReviewModel(R=5, damage="gradient", eps=eps)
    for th in [1.0, 0.95, 0.9]:
        rr = m.summarize(th, runs=200, seed=21)
        rob[f"{eps}|{th}"] = {"G": float(rr["G"].mean()), "p_collapse": float(rr["collapsed"].mean()),
                              "median_year": float(np.nanmedian(rr["collapse_year"])) if rr["collapsed"].any() else None}
val["eps_robustness"] = rob

results["validation"] = val
print(json.dumps({k: v for k, v in val.items() if k != "example"}, indent=1))
for row in val["example"]["years"]:
    print(row)
with open("results.json", "w") as f:
    json.dump(results, f, indent=1)
