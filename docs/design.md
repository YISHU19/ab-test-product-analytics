# Test design (written before looking at any results)

I wrote this before opening the data, so the decision rule cannot drift to fit what I see.

## Business question

Cookie Cats is a mobile puzzle game. Players hit "gates" that make them wait or pay to continue. The test moved the first gate from level 30 (control, `gate_30`) to level 40 (treatment, `gate_40`). Should the studio move the gate?

## Hypothesis

- H0: 7-day retention is the same under `gate_30` and `gate_40`.
- H1: 7-day retention differs between the two (two-sided, because moving the gate could help or hurt).

## Metrics

- Primary: 7-day retention (share of players who came back 7 days after install). Chosen because it is closer to long-term player value than 1-day retention.
- Secondary: 1-day retention.
- Guardrail: game rounds played in the first 14 days. Moving the gate should not reduce engagement. This is heavily skewed, so I will compare medians and a capped mean rather than a raw mean.

## Design choices (my decisions)

| Decision | Choice | Reason |
|---|---|---|
| Dataset | Cookie Cats | Has a primary metric plus a related secondary metric and a guardrail, which lets me practise choosing between them. |
| Primary metric and MDE | 7-day retention, MDE 1 percentage point | 1 pp is a change a studio would plausibly care about, and it keeps the test honest about whether it was big enough. |
| Significance level | 0.05, two-sided | Standard and easy to defend. |
| Bayesian view | Beta(1,1) flat prior | Simple, and with tens of thousands of players per arm the prior has almost no influence. |

(Reasons above are a first draft. Reword them in your own words before publishing.)

## Decision rule

- Ship `gate_40`: 7-day retention is higher, p < 0.05, and the guardrail has not got significantly worse.
- Do not ship: 7-day retention is significantly lower, or the 95% CI makes a drop of 1 pp or more plausible.
- Keep testing: anything else (difference not significant and the CI still too wide to rule out a 1 pp change either way).

## Checks I will run first

Duplicate users, group sizes and sample ratio mismatch (chi-square against a 50/50 split), missing values, and outliers in game rounds.
