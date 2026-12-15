r"""## 6. Model calibration table
"""

from model import PledgeReviewModel
from plotting import *

results = load_results()

calib = {}
for dmg in ["gradient", "equal"]:
    for R in RS:
        m = PledgeReviewModel(R=R, damage=dmg)
        calib[f"{dmg}|{R}"] = {"xA": float(m.emissions_share(m.a_nash)), "xC": float(m.emissions_share(m.a_coop)),
                               "tau_min": float(m.tau.min()), "tau_max": float(m.tau.max()), "tau_mean": float(m.tau.mean()),
                               "argmax_tau": int(np.argmax(m.tau)) + 1,
                               "tol": {str(th): int(m.tolerated_cheaters(th).min()) for th in THETAS}}
results["calib"] = calib
print(json.dumps(calib, indent=1))
with open("results.json", "w") as f:
    json.dump(results, f, indent=1)
