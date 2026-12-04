# Email test: should we send the men's and women's emails?

One-page summary for the marketing manager. Numbers come from `results/results.json`.

## The question

We emailed 64,000 existing customers (people who had bought in the past 12 months) in three equal groups: a men's merchandise email, a women's merchandise email, and no email. We then watched what each group did for two weeks. Do the emails get more people to buy?

## Recommendation

Send both emails to the wider customer base, with the men's email as the priority. Before the full rollout, check that the cost of sending is well below the extra revenue per customer in the table below, because this data has no cost or profit figures.

## Key findings (notes for me to rewrite in my own words)

- Men's email: 1.25% of customers bought, against 0.57% with no email. That is +0.68 percentage points (interval 0.47 to 0.89), more than double the control. A gap this large would be extremely unlikely if the email did nothing (p about 1.5e-13).
- Women's email: 0.88% bought, +0.31 percentage points (interval 0.13 to 0.50), about 54% more than the control. Clearly better than no email (p = 0.00016), but the size of the gain is much less certain than for the men's email.
- Extra spend per customer, compared with no email ($0.65): men's +$0.77, women's +$0.42. The average basket among buyers did not change (about $114 control, $114 men's, $122 women's), so the gain comes from more buyers, not bigger baskets.
- The men's email beat the women's email in this test (p = 0.0002). I did not plan this comparison, so treat it as a lead for the next test, not a firm result.
- The women's email worked mainly on first-time buyers in this data (+0.5 points, against about +0.1 for repeat buyers). This is the only segment difference that survives the multiple-comparisons correction.

## Charts

![Conversion by group](figures/fig1_conversion_by_arm.png)

![Bootstrap lift](figures/fig2_bootstrap_lift.png)

The dashed line in the second chart is the smallest lift I set out to detect (0.3 percentage points). Every men's email resample is above it. About half of the women's email resamples are below it.

## What could make this wrong

- Only two weeks of follow-up. I cannot say whether the lift lasts or whether customers simply bought earlier than they would have.
- Revenue, not profit, and no email cost or unsubscribe data.
- Only existing customers were tested. New customers may react differently.
- I could not check for repeat customers across groups because the data has no customer id.
