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
| `section1_main_results.py` | Main runs: emissions, promises kept, welfare gain G | Figs. 1–2 |
| `section2_runs_survival.py` | Individual runs and survival curves | Fig. 3 |
| `section3_country_gains.py` | Gain per country compared with Anarchy | Fig. 4 |
| `section4_tipping_point.py` | Tipping-point sweep over θ | Figs. 5–6, Table 2 |
| `section5_inequality.py` | Inequality sweep and equal-temptation counterfactual | Fig. 7 |
| `section6_calibration.py` | Calibration summary | |
| `section7_validation.py` | Validation checks, worked example run, mistake-rate check | Sections 3.2, 4.1, 4.4 |
| `run_all.py` | Runs every section in order | |

## How to run

```
pip install -r requirements.txt
python run_all.py
```

This takes about 10 seconds. Figures are saved to `figures/` and every number in the report is saved to `results.json`. Every section uses a fixed random seed, so the results are exactly reproducible. Each section file can also be run on its own (for example `python section4_tipping_point.py`).

Tested with Python 3.13, NumPy 2.5 and Matplotlib 3.11.
