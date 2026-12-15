"""Pledge-and-review climate cooperation model (final project version).

N countries choose an abatement share a_i in [0, 1] each year.
Emissions: e_i = e0_i (1 - a_i), with baseline emissions e0_i proportional to GDP Y_i.
World emissions share x = E / E0 = 1 - sum_i s_i a_i, with s_i = Y_i / sum(Y).

Yearly payoff (wealth - cost of cutting pollution - climate damage):
    U_i = Y_i * (1 - 0.5 * kappa * a_i^2 - v_i * delta * x^2)

Regimes
    Anarchy      : Nash equilibrium, every country best-responds for itself.
    Cooperation  : every country plays the cut that maximises the world's total payoff.
    Pledge&Review: every country pledges the cooperative cut; each year it keeps the
                   pledge if rho_i >= theta * tau_i, where rho_i is the share of the other
                   countries that kept last year and tau_i is its temptation to cheat.
                   A cheater plays its myopic best response. With probability eps a
                   country does the opposite of what it intended (a mistake).
"""
import numpy as np

KAPPA = 0.257   # abatement cost scale
DELTA = 0.100   # climate sensitivity (damage at business-as-usual = v_i * DELTA of GDP)


class PledgeReviewModel:
    def __init__(self, N=20, T=100, R=1.0, damage="gradient", kappa=KAPPA, delta=DELTA,
                 eps=0.02, v_hi=0.9, v_lo=0.1):
        self.N, self.T, self.R = N, T, R
        self.kappa, self.delta, self.eps = kappa, delta, eps
        self.damage = damage
        # Countries ordered poorest (index 0) to richest (index N-1).
        self.Y = np.linspace(100.0, 100.0 * R, N)
        self.s = self.Y / self.Y.sum()                 # share of baseline emissions
        if damage == "equal":
            self.v = np.full(N, 0.5 * (v_hi + v_lo))
        elif damage == "gradient":                      # poorest hit hardest
            self.v = np.linspace(v_hi, v_lo, N)
        else:
            raise ValueError(damage)
        self.a_nash = self._nash()
        self.a_coop = self._coop()
        self.tau = self._temptation()

    # ----- payoffs ---------------------------------------------------------------
    def emissions_share(self, a):
        return 1.0 - (a * self.s).sum(axis=-1)

    def payoff(self, a):
        """a: (..., N) abatement -> (..., N) yearly payoff in absolute wealth units."""
        x = self.emissions_share(a)[..., None]
        return self.Y * (1.0 - 0.5 * self.kappa * a ** 2 - self.v * self.delta * x ** 2)

    # ----- best responses and equilibria -----------------------------------------
    def best_response(self, a_others):
        """Myopic best response of every country to the others' abatement a_others (..., N).
        FOC: kappa*Y_i*a_i = 2*v_i*delta*Y_i*s_i*x  ->  closed form, x linear in a_i."""
        c = 2.0 * self.v * self.delta * self.s / self.kappa
        S_minus = (a_others * self.s).sum(axis=-1, keepdims=True) - a_others * self.s
        return np.clip(c * (1.0 - S_minus) / (1.0 + c * self.s), 0.0, 1.0)

    def _nash(self, iters=500):
        a = np.zeros(self.N)
        for _ in range(iters):
            a_new = self.best_response(a)
            if np.max(np.abs(a_new - a)) < 1e-13:
                break
            a = a_new
        return a_new

    def _coop(self):
        # FOC of total payoff: kappa*Y_i*a_i = 2*delta*x*s_i*sum_j v_j Y_j -> same a for all
        k = 2.0 * self.delta * (self.v * self.Y).sum() / (self.kappa * self.Y.sum())
        return np.full(self.N, k / (1.0 + k))

    def _temptation(self):
        """tau_i = (money saved - extra damage) / cost of the promise,
        evaluated when every other country keeps its pledge."""
        tau = np.zeros(self.N)
        for i in range(self.N):
            a = self.a_coop.copy()
            a_dev = a.copy()
            a_dev[i] = self.best_response(a)[i]
            cost = lambda ai: 0.5 * self.kappa * self.Y[i] * ai ** 2
            dmg = lambda aa: self.Y[i] * self.v[i] * self.delta * self.emissions_share(aa) ** 2
            saved = cost(a[i]) - cost(a_dev[i])
            extra = dmg(a_dev) - dmg(a)
            tau[i] = (saved - extra) / cost(a[i])
        return tau

    def tolerated_cheaters(self, theta):
        """Largest number of other countries that may break the pledge while country i keeps it."""
        return np.floor((self.N - 1) * (1.0 - theta * self.tau) + 1e-12).astype(int)

    # ----- regimes ---------------------------------------------------------------
    def run_static(self, a):
        """Deterministic regime that plays the same abatement every year."""
        u = self.payoff(a)
        return np.full(self.T, self.emissions_share(a)), np.tile(u, (self.T, 1))

    def run_pledge(self, theta, runs=50, seed=0):
        """Vectorised over runs. Returns dict of arrays with a leading runs axis."""
        rng = np.random.default_rng(seed)
        N, T = self.N, self.T
        kept = np.ones((runs, N), dtype=bool)        # year 0: everybody pledges
        a_prev = np.tile(self.a_coop, (runs, 1))
        x_hist = np.zeros((runs, T))
        keep_hist = np.zeros((runs, T))
        u_hist = np.zeros((runs, T, N))
        thresh = theta * self.tau
        for t in range(T):
            if t == 0:
                intend = np.ones((runs, N), dtype=bool)
            else:
                rho = (kept.sum(axis=1, keepdims=True) - kept) / (N - 1)
                intend = rho >= thresh - 1e-12
            mistake = rng.random((runs, N)) < self.eps
            kept = intend ^ mistake
            a = np.where(kept, self.a_coop, self.best_response(a_prev))
            x_hist[:, t] = self.emissions_share(a)
            keep_hist[:, t] = kept.mean(axis=1)
            u_hist[:, t, :] = self.payoff(a)
            a_prev = a
        return dict(x=x_hist, keep=keep_hist, u=u_hist)

    def summarize(self, theta, runs=50, seed=0):
        res = self.run_pledge(theta, runs, seed)
        _, uA = self.run_static(self.a_nash)
        _, uC = self.run_static(self.a_coop)
        WA, WC = uA.sum(), uC.sum()
        W = res["u"].sum(axis=(1, 2))
        res["G"] = (W - WA) / (WC - WA)
        # per-country gain vs anarchy, % of own wealth per year
        res["gain"] = 100 * (res["u"].mean(axis=1) - uA[0]) / self.Y
        res["gain_coop"] = 100 * (uC[0] - uA[0]) / self.Y
        below = res["keep"] < 0.5
        res["collapsed"] = below.any(axis=1)
        res["collapse_year"] = np.where(res["collapsed"], below.argmax(axis=1) + 1, np.nan)
        res["xA"], res["xC"] = self.emissions_share(self.a_nash), self.emissions_share(self.a_coop)
        return res
