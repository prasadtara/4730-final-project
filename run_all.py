"""Run every section in order. Figures go to figures/, numbers to results.json."""
import runpy

SECTIONS = [
    "section1_main_results.py",
    "section2_runs_survival.py",
    "section3_country_gains.py",
    "section4_tipping_point.py",
    "section5_inequality.py",
    "section6_calibration.py",
    "section7_validation.py",
]

for path in SECTIONS:
    print(f"\n===== {path} =====")
    runpy.run_path(path, run_name="__main__")
