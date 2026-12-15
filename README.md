# Do Promises Alone Hold a Climate Deal Together?

Code for the CS4730 final project *Simulating Pledge-and-Review Climate Cooperation with Conditionally Cooperative Nations*.

The simulation has 20 countries over 100 years under three regimes:

- **Anarchy**: every country plays its best response (Nash equilibrium).
- **Cooperation**: every country makes the cut that maximises world payoff.
- **Pledge & Review**: every country promises the cooperative cut and keeps it only if enough other countries kept theirs last year. Each country makes a mistake 2% of the time.

## Files

| File | What it does | Report |
|---|---|---|
| `model.py` | The model: payoffs, Nash equilibrium, cooperative cut, temptation, the pledge-and-review simulation | Section 2 |
| `plotting.py` | Shared settings, plot style, helpers for `results.json` | |
| `section1_main_results.py` | Main runs: emissions, promises kept, welfare gain G | Section 4.1, Fig. 1 |
| `section2_runs_survival.py` | Individual runs and survival curves | Section 4.1, Fig. 2 |
| `section3_country_gains.py` | Gain per country compared with Anarchy | Section 4.1 (text) |
| `section4_tipping_point.py` | Tipping-point sweep over θ | Section 4.2, Figs. 3–4, Table 2 |
| `section5_inequality.py` | Inequality sweep and equal-temptation counterfactual | Section 4.3, Fig. 5 |
| `section6_calibration.py` | Calibration summary | |
| `section7_validation.py` | Validation checks, worked example run, mistake-rate check | Section 3, Section 4.1 (Table 1), Section 4.4 |
| `run_all.py` | Runs every section in order | |

## How to run

```
pip install -r requirements.txt
python run_all.py
```

Figures are saved to `figures/` and the main numbers in the report are saved to `results.json`. Every section uses a fixed random seed, so the results are exactly reproducible. Each section file can also be run on its own (for example `python section4_tipping_point.py`).

The numbers in the figure file names follow the order in which the scripts create them, not the figure numbers in the report:

| File in `figures/` | Report |
|---|---|
| `fig1_main_ribbons` | Fig. 1 |
| `fig2_welfare_bars` | Not shown |
| `fig3_runs_survival` | Fig. 2 |
| `fig4_country_gains` | Not shown |
| `fig5_tipping_G` | Fig. 3 |
| `fig6_tipping_collapse` | Fig. 4 |
| `fig7_inequality` | Fig. 5 |

Tested with Python 3.13, NumPy 2.5 and Matplotlib 3.11.
