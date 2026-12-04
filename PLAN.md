# Plan

- [x] 0. Set up repo, virtual environment, .gitignore
- [x] 1. Choose dataset (decision 1: Hillstrom email test; Cookie Cats dropped because it needed a Kaggle login)
- [x] 2. Download hillstrom.csv with src/download_data.py (no login)
- [x] 3. Decisions 2 to 4: conversion, MDE 0.3 pp, Bonferroni alpha 0.025 per test, flat Beta(1,1) prior
- [x] 4. Write docs/design.md (question, hypothesis, metrics, decision rule) BEFORE looking at results
- [ ] 5. Data checks: duplicates, SRM chi-square, group sizes, outliers
- [ ] 6. Power analysis
- [ ] 7. Main analysis: rates, CIs, z-test, lift, bootstrap, Bayesian comparison
- [ ] 8. Segment check with multiple-comparison correction
- [ ] 9. Exploratory notebook 01_exploration.ipynb (including dead ends)
- [ ] 10. Clean script src/analysis.py
- [ ] 11. Recommendation and REPORT.md (findings as bullet notes for me to rewrite)
- [ ] 12. README.md and LEARNING.md
- [ ] 13. Ask before pushing to GitHub (YISHU19/ab-test-product-analytics)
