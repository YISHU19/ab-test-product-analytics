# ab-test-product-analytics

Analysis of a randomised email marketing experiment: did the men's and women's emails increase purchases compared with sending nothing?

## Business problem

An online retailer emailed 64,000 existing customers, split into three equal groups: men's merchandise email, women's merchandise email, and no email. The question for a marketing manager is whether either email should be sent to the wider customer base. I wrote the hypotheses, metrics and decision rule in [docs/design.md](docs/design.md) before comparing any email group with the control.

## Data

- Source: Kevin Hillstrom's MineThatData E-Mail Analytics and Data Mining Challenge (2008) [1].
- Size: 64,000 rows, 12 columns, no missing values. One row per customer. Groups: 21,306 control, 21,307 men's email, 21,387 women's email.
- Fields: customer details (recency, past spend, new or existing, channel, region), the group, and three outcomes after two weeks (visited the site, bought, amount spent).
- Licence: I could not find an explicit licence. The author published the file for the public challenge and it is free to download. Because the licence is unclear, I do not commit the data. `src/download_data.py` fetches it from the original source. Check the terms yourself before reusing it.

I first chose the Cookie Cats mobile game test, but it needs a Kaggle login. I switched to this dataset because it downloads directly and is less commonly used, which makes the project more my own.

## Approach

1. Design first: hypotheses, primary metric (conversion), secondary metrics (visit rate, spend per customer) and a decision rule, written before the analysis.
2. Data checks: missing values, sample ratio mismatch (chi-square against an equal three-way split), and balance of customer fields across groups.
3. Power analysis for a 0.3 percentage point lift, and the smallest lift this test could detect.
4. Two comparisons against control, each with a two-proportion z-test, a confidence interval for the difference, absolute and relative lift, a bootstrap check [2] and a Bayesian comparison with a flat Beta(1,1) prior. Rerunning the bootstrap with two other seeds moved the interval ends by less than 0.01 percentage points.
5. Segment checks with a Holm correction [3] for the many tests, plus interaction tests for whether the effect really differs between segments.
6. Recommendation and a one-page stakeholder summary in [REPORT.md](REPORT.md).

### Decisions I made

| Decision | My choice | Why |
|---|---|---|
| Dataset | Hillstrom email test | No login needed, and less common than Cookie Cats. |
| Primary metric and minimum detectable effect | Conversion, 0.3 percentage points | A purchase is what the business pays for. 0.3 points is roughly a 50% relative lift on the 0.57% baseline. |
| Significance level | 0.05 overall, 0.025 per comparison (Bonferroni) | Two comparisons share the 0.05 false positive budget. |
| Bayesian view | Beta(1,1) flat prior | Simple, and with 21,000 per group the prior has almost no influence. |

## Key findings

- Both emails increased purchases. The men's email lifted conversion from 0.57% to 1.25% (+0.68 percentage points, more than double). The women's email lifted it to 0.88% (+0.31 points, about 54% higher).
- The men's result is clear. Its interval (0.47 to 0.89 points) sits well above my 0.3 point target. The women's result is less certain. Its interval (0.13 to 0.50 points) straddles the target, and the Bayesian chance that the lift beats 0.3 points is only about 55%.
- The test was large enough. I needed about 14,989 customers per group for 80% power and each group had at least 21,306. The group sizes and customer fields also checked out, so I trust the randomisation.
- The gain came from more buyers, not bigger orders. Average spend among buyers was about the same in every group. Spend per customer rose by $0.77 for the men's email and $0.42 for the women's email.
- Segments need care. Of 34 segment tests, 25 looked significant until I corrected for multiple tests, which left 13. Only the women's email difference between new and existing customers was a real difference in effect (Holm p = 0.010), and I would want to confirm it in a new test.

## Charts

![Conversion by group](figures/fig1_conversion_by_arm.png)
![Bootstrap lift](figures/fig2_bootstrap_lift.png)
![Segment lifts](figures/fig3_segment_lifts.png)
![Spend per customer](figures/fig4_spend_by_arm.png)

## How to run it

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python src/download_data.py
python src/analysis.py
jupyter lab notebooks/01_exploration.ipynb
```

`analysis.py` writes the charts to `figures/` and the numbers to `results/results.json`. It takes under a minute. I used Python 3.14 on Windows.

## Project structure

```
data/                 raw data (downloaded, not committed)
docs/design.md        design and decision rule, written before the analysis
notebooks/            01_exploration.ipynb, EDA including dead ends
src/download_data.py  fetches the dataset
src/analysis.py       checks, power, tests, bootstrap, Bayesian, segments, charts
figures/              charts used in the report
results/results.json  every number quoted in the report
REPORT.md             one-page stakeholder summary
LEARNING.md           plain-English notes and interview questions
PLAN.md               working plan
```

## Skills shown

Experiment design and pre-specified decision rules, sample ratio mismatch and randomisation checks, power analysis, two-proportion tests, confidence intervals, bootstrap, Bayesian A/B comparison, multiple-comparison correction, interaction testing, pandas, statsmodels, matplotlib, writing for a non-technical reader.

## Limitations

- No customer id, so I could not check for duplicate customers or people in more than one group.
- Two weeks of follow-up only, and no dates, so I could not check for novelty effects or day-by-day patterns.
- Only customers who had bought in the past 12 months were included.
- Revenue, not profit. No email cost, unsubscribe or complaint data, so there is no real guardrail metric.
- The Bonferroni split is conservative. The segment tests are underpowered, so a segment that is not significant does not mean no effect there.
- The men's vs women's comparison was not planned and is exploratory.
- This is a one-off analysis of a 2008 dataset. It is not production code and not a recommendation for any real business.

## What I'd do next

- Extend the follow-up window beyond two weeks to see whether the lift lasts or whether customers just bought sooner.
- Add the cost of sending each email so I can turn the lift into expected profit, which is what the retailer needs.
- Run a planned, properly sized test of men's against women's email, since my comparison here was an afterthought.
- Re-test the new versus existing customer difference for the women's email in a fresh experiment before acting on it.

## References

[1] K. Hillstrom, "The MineThatData E-Mail Analytics and Data Mining Challenge," MineThatData, Mar. 2008. [Online]. Available: http://www.minethatdata.com/Kevin_Hillstrom_MineThatData_E-MailAnalytics_DataMiningChallenge_2008.03.20.csv

[2] B. Efron, "Bootstrap methods: Another look at the jackknife," *Ann. Statist.*, vol. 7, no. 1, pp. 1-26, 1979.

[3] S. Holm, "A simple sequentially rejective multiple test procedure," *Scand. J. Statist.*, vol. 6, no. 2, pp. 65-70, 1979.

[4] E. B. Wilson, "Probable inference, the law of succession, and statistical inference," *J. Amer. Statist. Assoc.*, vol. 22, no. 158, pp. 209-212, 1927.

[5] J. Cohen, *Statistical Power Analysis for the Behavioral Sciences*, 2nd ed. Hillsdale, NJ, USA: Lawrence Erlbaum, 1988.

[6] S. Seabold and J. Perktold, "Statsmodels: Econometric and statistical modeling with Python," in *Proc. 9th Python in Science Conf.*, 2010, pp. 92-96.

[7] R. Kohavi, D. Tang, and Y. Xu, *Trustworthy Online Controlled Experiments*. Cambridge, U.K.: Cambridge Univ. Press, 2020.
