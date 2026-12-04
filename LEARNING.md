# Learning notes

Plain-English notes so I can explain every step. All numbers come from `results/results.json`.

## What each step does and why

1. Design first (`docs/design.md`). I wrote the question, hypotheses, metrics and decision rule before comparing groups. If I decide the rule after seeing the results, I can pick whichever rule makes the result look good. Writing it first stops that.

2. Data checks. Missing values: none. Group sizes: 21,306 / 21,307 / 21,387. The sample ratio mismatch (SRM) check asks whether those sizes are what a fair three-way split would give. The chi-square p-value was 0.90, so yes. I also compared customer fields across groups (region, past spend, and so on). They were balanced, so the groups were alike before the emails, and the randomisation looks sound.

3. Power analysis. Power is the chance of detecting an effect that is really there. With a 0.57% baseline, detecting a 0.3 percentage point lift at 80% power and alpha 0.025 needs about 14,989 customers per group. We had at least 21,306, which gives about 92% power. The smallest lift this test could reliably detect is about 0.25 percentage points.

4. Main analysis. For each email against control I computed: conversion rates with 95% Wilson intervals, a two-proportion z-test, the absolute lift (difference in percentage points) and relative lift (difference divided by the control rate), a bootstrap interval, and a Bayesian probability that the email beats control.

5. Segment checks. I split by new vs existing customer, channel, region, past spend and recency (recent buyers against older ones), giving 34 tests. With 34 tests at 0.05 you expect about 1.7 false alarms even if nothing is going on, so I applied the Holm correction. I also ran interaction tests, which ask directly whether the effect differs between segments.

6. Recommendation. I applied the pre-written rule: send an email if conversion is higher with p below 0.025 and spend per customer is not lower. Both emails pass.

## Main concepts in simple terms

- p-value: how surprising the data would be if the email did nothing. A small p-value says "this gap would be rare if there were no effect". It is not the probability that the email works, and it says nothing about how big the effect is.
- Confidence interval: a range of effect sizes that fit the data. Men's email: +0.47 to +0.89 percentage points. If I repeated the experiment many times, intervals built this way would contain the true effect about 95% of the time (here 97.5% because of the Bonferroni adjustment).
- Statistical power: the chance a test spots a real effect of a given size. Low power means real effects get missed.
- Type I error: a false alarm, concluding there is an effect when there is none. Controlled by alpha.
- Type II error: a miss, failing to see an effect that is real. It equals 1 minus power.
- Peeking: checking results repeatedly during a test and stopping when p dips below 0.05. Each look is another chance for a false alarm, so the real false positive rate climbs well above 5%. This dataset has no dates, so I could not simulate peeking on it. The fix is to fix the sample size in advance, or use methods built for repeated looks.
- SRM: sample ratio mismatch. If the group sizes differ from the planned split by more than chance allows, something broke in assignment or logging, and the results cannot be trusted until that is explained. I passed (p = 0.90).
- Multiple comparisons: the more tests you run, the more likely one comes out significant by chance. Bonferroni (divide alpha by the number of tests) and Holm (a slightly less strict version) both control this.
- Bootstrap: resample the data with replacement many times and see how much the result moves. It makes fewer assumptions than a formula, so it is a good cross-check.
- Bayesian view: instead of a p-value, it gives a probability that treatment beats control, given the data and a prior. With a flat prior and 21,000 customers per group, it gives nearly the same answer as the usual test.

## Ten likely interview questions

1. What was the question and what did you decide? Whether the men's and women's emails raise purchases compared with no email. Both did. Men's: 1.25% vs 0.57%. Women's: 0.88% vs 0.57%. I recommended sending both, men's first, subject to the cost of sending.

2. Why conversion as the primary metric? A purchase is what the business pays for. Visit rate is easier to move but a visit earns nothing. I kept visits and spend as secondary metrics.

3. How did you choose the sample size or minimum detectable effect? The data was already collected, so I asked whether it was big enough for the lift I cared about. I chose 0.3 percentage points, about a 50% relative lift on 0.57%. It needs about 14,989 per group, we had 21,306, so power was about 92%.

4. Why alpha 0.025 and not 0.05? I ran two comparisons against one control. Splitting 0.05 across them (Bonferroni) keeps the overall false positive rate at 0.05. It is slightly conservative. Both results were far below 0.025, so the choice did not change the conclusion.

5. What is a p-value, and what is it not? It is the probability of data at least this extreme if there were truly no effect. It is not the probability the email works. For the women's email p = 0.00016 only tells me the effect is not zero. The interval (0.13 to 0.50 points) tells me how big it might be.

6. The women's email was significant, so why are you less sure about it? Its lift was +0.31 points, close to my 0.3 target, with an interval from 0.13 to 0.50. The Bayesian chance that the lift exceeds 0.3 points is only about 55%. So it very likely helps, but the size is uncertain, and that matters for profit.

7. What is SRM and did you have it? SRM means the group sizes do not match the planned split more than chance allows, which usually points to a bug. My chi-square test gave p = 0.90, so no problem.

8. Why did you run a bootstrap as well as a z-test? As a check that the answer does not depend on the normal approximation. The bootstrap intervals (men's 0.47 to 0.88, women's 0.13 to 0.49 points) matched the formula intervals closely. I also reran the bootstrap with two other random seeds (1 and 2): the interval ends moved by less than 0.01 percentage points (men's lower end 0.474 to 0.479, upper end 0.882 to 0.887; women's lower end 0.124 to 0.133, upper end 0.494 every time).

9. What about the segment results? I ran 34 segment tests. 25 were significant at 0.05 before correction, but 13 after Holm, and most of those only reflect the overall effect being present in the segment. The right question is whether the effect differs between segments. The interaction tests say it did only for the women's email by new vs existing customer (Holm p = 0.010), and I would want to confirm that in a new test before acting on it.

10. What are the limitations? No customer id, so no duplicate check. Two weeks of follow-up. Only people who bought in the past year. Revenue not profit, no email cost or unsubscribe data. The men's vs women's comparison was not planned. And it is a 2008 dataset, so it says nothing about a real business today.

## Things I got wrong or abandoned (see the notebook)

- I looked for duplicate customers using identical fields, but with no customer id this proved nothing, so I listed it as a limitation.
- I tried a log transform on spend. 99% of customers spent nothing, so it did not help and gave a suspiciously tiny p-value. I used a bootstrap on the plain difference instead.
- I tried pooling both emails. It hid the fact that the two emails differ, so I kept two separate comparisons.
