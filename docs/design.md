# Test design (written before looking at any treatment results)

I wrote this before comparing any email arm with the control. The only thing I looked at first was the size of each arm and the control group's baseline rates, which I needed for the power calculation.

## Business question

An online retailer ran a randomised email campaign. Customers were split into three groups: a men's merchandise email, a women's merchandise email, and no email (control). Should the retailer send either email to the wider customer base?

## Hypotheses

Two pre-set comparisons, each against the control:

- Mens email vs no email
- Womens email vs no email

For each: H0 is that the conversion rate is the same as the control. H1 is that it differs (two-sided, since an email could in principle put people off).

## Metrics

- Primary: conversion, meaning a purchase within two weeks of the email (0/1 per customer).
- Secondary: visit rate (visited the website within two weeks) and spend per customer. Spend is heavily skewed with mostly zeros, so I will use a bootstrap for it.
- Guardrail: the data has no unsubscribe, complaint or cost fields, so there is no true guardrail. Spend per customer is my closest check that conversion gains are not coming from much smaller baskets. This is a limitation and I will say so.

## Design choices (my decisions)

| Decision | Choice | Reason |
|---|---|---|
| Dataset | Hillstrom email test | Real randomised marketing experiment with three arms and customer fields. Free to download without a login, and less common than Cookie Cats. |
| Primary metric and MDE | Conversion, MDE 0.3 percentage points | A purchase is what the business pays for. The control baseline is 0.57%, so 0.3 pp is roughly a 50% relative lift. |
| Significance level | 0.05 overall, 0.025 per comparison (Bonferroni, two tests) | I am running two tests, so each gets half of the 0.05 budget to keep the family-wise false positive rate at 0.05. |
| Bayesian view | Beta(1,1) flat prior | Simple, and with about 21,000 customers per arm the prior has almost no influence. |

(Reasons above are a first draft. Reword them in your own words before publishing.)

## Decision rule (per email version)

- Send it: conversion is higher than control with p < 0.025, and spend per customer is not lower than control.
- Do not send it: the 95% interval for the lift (Bonferroni-adjusted) rules out a gain of 0.3 pp or more.
- Keep testing: anything else.

## Checks I will run first

Duplicate rows, missing values, arm sizes and sample ratio mismatch (chi-square against an equal three-way split), and balance of customer fields across arms (a randomisation check).
