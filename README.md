# Day 15 – Exploratory Statistics Inference: E-commerce Product Catalogue

## Objective
Explore 15,000 product records with scatter trends, category boxplots, numerical skewness summaries, and one-way ANOVA for category-level sales differences.

## Setup (Windows PowerShell)
```powershell
py -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python run.py
```

## Outputs
- `outputs/scatter_trend.png`
- `outputs/category_boxplots.png`
- `outputs/skewness_report.csv`
- `outputs/anova_results.json`
- `outputs/benchmark.json`
- `outputs/tradeoffs_report.md`

## Statistical interpretation
Scatter trends indicate association, not causation. Boxplots show median, IQR and potential outliers; numerical skewness is calculated separately. One-way ANOVA tests the null hypothesis that all category mean sales are equal. If p < alpha, at least one mean differs; post-hoc testing (e.g. Tukey HSD) is needed to identify which pairs differ.

## Assumptions
ANOVA assumes independent observations, approximately normal residuals within groups, and equal group variances. Check assumptions before interpreting results. Use Welch ANOVA if variances are unequal. Large samples can make small differences statistically significant; consider effect size and confidence intervals.

## Tests and security
```powershell
pytest -q
python -m pip install pip-audit
pip-audit
```
GitHub Actions runs tests on every push and pull request.

## Benchmark
The included synthetic dataset has exactly 15,000 records. Run `python run.py`; actual elapsed seconds and throughput are saved in `outputs/benchmark.json`. Runtime depends on your hardware.

## Design notes and trade-offs
- Seaborn/Matplotlib provide clear plots but image generation costs time and memory.
- Boxplots flag outliers but do not directly quantify skewness.
- ANOVA detects evidence of mean differences but does not identify pairs without post-hoc tests.
- Statistical significance is not practical significance.
- Synthetic data is reproducible but is not a real retailer's sales history.

## One-command run
After setup, execute `python run.py`.
