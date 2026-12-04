# Email test: should we send the men's and women's emails?

One-page summary for the marketing manager. Numbers come from `results/results.json`.

## The question

We emailed 64,000 existing customers (people who had bought in the past 12 months) in three equal groups: a men's merchandise email, a women's merchandise email, and no email. We then watched what each group did for two weeks. Do the emails get more people to buy?

## Recommendation

Send both emails to the wider customer base, with the men's email as the priority. Before the full rollout, check that the cost of sending is well below the extra revenue per customer in the table below, because this data has no cost or profit figures.

## Key findings

- The men's email works clearly. 1.25% of customers bought, against 0.57% with no email. That is +0.68 percentage points, with a likely range of 0.47 to 0.89. A gap this large would be extremely unlikely if the email did nothing.
- The women's email also works, but by less and with more doubt. 0.88% bought, which is +0.31 points, with a likely range of 0.13 to 0.50. It is better than no email, but I cannot say it clears my 0.3 point target.
- The extra revenue comes from more buyers, not bigger orders. Average spend per customer was $0.65 with no email, and rose by $0.77 (men's) and $0.42 (women's). The average order among buyers stayed at about $114 to $122.
- The men's email beat the women's email (p = 0.0002). I did not plan this comparison, so it is a lead for a future test, not a firm result.
- The women's email worked mainly on first-time buyers (+0.5 points, against about +0.1 for repeat buyers). It is the only segment difference that survives the correction for running many tests.

## Charts

![Conversion by group](figures/fig1_conversion_by_arm.png)

![Bootstrap lift](figures/fig2_bootstrap_lift.png)

The dashed line in the second chart is the smallest lift I set out to detect (0.3 percentage points). Every men's email resample is above it. About half of the women's email resamples are below it.

## What could make this wrong

- Only two weeks of follow-up. I cannot say whether the lift lasts or whether customers simply bought earlier than they would have.
- Revenue, not profit, and no email cost or unsubscribe data.
- Only existing customers were tested. New customers may react differently.
- I could not check for repeat customers across groups because the data has no customer id.
