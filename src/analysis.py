"""A/B test analysis for the Hillstrom email experiment.

Run from the project root:  python src/analysis.py
Reads data/hillstrom.csv, writes figures/ and results/results.json.
The design (hypotheses, metrics, decision rule) is in docs/design.md.
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import (proportion_confint,
                                          proportion_effectsize,
                                          proportions_ztest)

ROOT = os.path.join(os.path.dirname(__file__), "..")
CONTROL = "No E-Mail"
ARMS = ["Mens E-Mail", "Womens E-Mail"]
ALPHA_FAMILY = 0.05
ALPHA = ALPHA_FAMILY / len(ARMS)   # Bonferroni: two comparisons, 0.025 each
MDE = 0.003                        # 0.3 percentage points, set before the analysis
N_BOOT = 5000
SEED = 42  # TODO 3 (mine): rerun with two other seeds and check the bootstrap intervals barely move
rng = np.random.default_rng(SEED)

# Colour-blind safe: grey for control, blue and orange for the two emails
COLOURS = {CONTROL: "#7f7f7f", "Mens E-Mail": "#0072B2", "Womens E-Mail": "#D55E00"}

results = {}


def load():
    df = pd.read_csv(os.path.join(ROOT, "data", "hillstrom.csv"))
    return df


def data_checks(df):
    out = {}
    out["rows"] = len(df)
    out["missing_values"] = int(df.isna().sum().sum())
    # There is no customer id, so duplicate rows are only a rough check:
    # two different customers can have identical values.
    out["identical_rows"] = int(df.duplicated().sum())

    counts = df["segment"].value_counts()
    out["arm_sizes"] = counts.to_dict()
    # SRM: are the arm sizes consistent with an equal three-way split?
    chi2, p = stats.chisquare(counts.values)
    out["srm_chi2"] = float(chi2)
    out["srm_p"] = float(p)

    # Randomisation check: customer fields should look the same in every arm
    balance = {}
    for col in ["history_segment", "zip_code", "newbie", "channel"]:
        table = pd.crosstab(df[col], df["segment"])
        balance[col] = float(stats.chi2_contingency(table)[1])
    for col in ["recency", "history"]:
        groups = [g[col].values for _, g in df.groupby("segment")]
        balance[col] = float(stats.kruskal(*groups)[1])
    out["balance_p_values"] = balance
    return out


def power_check(df):
    n_per_arm = int(df["segment"].value_counts().min())
    p0 = df.loc[df.segment == CONTROL, "conversion"].mean()
    solver = NormalIndPower()
    es = proportion_effectsize(p0 + MDE, p0)
    n_needed = solver.solve_power(es, alpha=ALPHA, power=0.8, ratio=1)
    power_now = solver.power(es, nobs1=n_per_arm, alpha=ALPHA, ratio=1)

    # Smallest absolute lift this test could detect with 80% power
    es_min = solver.solve_power(nobs1=n_per_arm, alpha=ALPHA, power=0.8, ratio=1)
    lo, hi = 0.0, 0.05
    for _ in range(60):  # simple bisection on the lift
        mid = (lo + hi) / 2
        if proportion_effectsize(p0 + mid, p0) < es_min:
            lo = mid
        else:
            hi = mid
    return {
        "baseline_conversion": float(p0),
        "mde_abs": MDE,
        "alpha_per_test": ALPHA,
        "n_needed_per_arm": float(n_needed),
        "n_available_per_arm": n_per_arm,
        "power_at_mde": float(power_now),
        "smallest_detectable_lift_80pct_power": float(hi),
    }


def bootstrap_diff(t, c, reps=N_BOOT):
    """Resample customers with replacement in each arm, return diffs in means."""
    diffs = np.empty(reps)
    for i in range(reps):
        diffs[i] = (rng.choice(t, len(t)).mean() - rng.choice(c, len(c)).mean())
    return diffs


def compare_conversion(df, arm):
    t = df.loc[df.segment == arm, "conversion"].values
    c = df.loc[df.segment == CONTROL, "conversion"].values
    xt, xc, nt, nc = t.sum(), c.sum(), len(t), len(c)
    pt, pc = xt / nt, xc / nc
    diff = pt - pc

    # Two-proportion z-test (pooled variance under H0)
    z, p = proportions_ztest([xt, xc], [nt, nc])

    # CI for the difference (unpooled), at the Bonferroni-adjusted level
    se = np.sqrt(pt * (1 - pt) / nt + pc * (1 - pc) / nc)
    zcrit = stats.norm.ppf(1 - ALPHA / 2)
    ci = (diff - zcrit * se, diff + zcrit * se)

    boot = bootstrap_diff(t, c)
    boot_ci = np.percentile(boot, [100 * ALPHA / 2, 100 * (1 - ALPHA / 2)])

    # Bayesian view: Beta(1,1) prior, so posterior is Beta(1 + x, 1 + n - x)
    post_t = rng.beta(1 + xt, 1 + nt - xt, 200_000)
    post_c = rng.beta(1 + xc, 1 + nc - xc, 200_000)
    d = post_t - post_c

    return {
        "n_treat": nt, "n_control": nc,
        "conv_treat": float(pt), "conv_control": float(pc),
        "conv_treat_ci95": [float(v) for v in proportion_confint(xt, nt, method="wilson")],
        "conv_control_ci95": [float(v) for v in proportion_confint(xc, nc, method="wilson")],
        "abs_lift": float(diff),
        "rel_lift": float(diff / pc),
        "z": float(z), "p_value": float(p),
        "diff_ci_adjusted": [float(v) for v in ci],
        "bootstrap_ci_adjusted": [float(v) for v in boot_ci],
        "bayes_prob_treatment_better": float((d > 0).mean()),
        "bayes_prob_lift_over_mde": float((d > MDE).mean()),
        "bayes_expected_loss_if_ship": float(np.maximum(-d, 0).mean()),
        "bayes_credible_interval_95": [float(v) for v in np.percentile(d, [2.5, 97.5])],
        "_boot": boot,
    }


def compare_secondary(df, arm):
    out = {}
    t = df[df.segment == arm]
    c = df[df.segment == CONTROL]
    # Visit rate
    z, p = proportions_ztest([t.visit.sum(), c.visit.sum()], [len(t), len(c)])
    out["visit_treat"] = float(t.visit.mean())
    out["visit_control"] = float(c.visit.mean())
    out["visit_p_value"] = float(p)
    # Spend per customer: skewed with mostly zeros, so bootstrap the difference
    boot = bootstrap_diff(t.spend.values, c.spend.values)
    out["spend_per_customer_treat"] = float(t.spend.mean())
    out["spend_per_customer_control"] = float(c.spend.mean())
    out["spend_diff"] = float(t.spend.mean() - c.spend.mean())
    out["spend_diff_bootstrap_ci95"] = [float(v) for v in np.percentile(boot, [2.5, 97.5])]
    out["spend_welch_p_value"] = float(stats.ttest_ind(t.spend, c.spend, equal_var=False)[1])
    # Spend among buyers only: is the basket size different?
    tb, cb = t.loc[t.conversion == 1, "spend"], c.loc[c.conversion == 1, "spend"]
    out["avg_spend_per_buyer_treat"] = float(tb.mean())
    out["avg_spend_per_buyer_control"] = float(cb.mean())
    out["buyers_treat"] = int(len(tb))
    out["buyers_control"] = int(len(cb))
    return out


def segment_checks(df):
    """Conversion lift inside each customer segment, for each email arm."""
    rows = []
    # recency is months since last purchase, so 1 to 3 means a recent buyer
    df = df.assign(recency_group=np.where(df.recency <= 3, "recent (1-3)", "older (4-12)"))
    for col in ["newbie", "channel", "zip_code", "history_segment", "recency_group"]:
        for level in sorted(df[col].unique()):
            for arm in ARMS:
                sub = df[df[col] == level]
                t = sub[sub.segment == arm].conversion
                c = sub[sub.segment == CONTROL].conversion
                if t.sum() + c.sum() == 0:
                    continue
                _, p = proportions_ztest([t.sum(), c.sum()], [len(t), len(c)])
                diff = t.mean() - c.mean()
                se = np.sqrt(t.mean() * (1 - t.mean()) / len(t)
                             + c.mean() * (1 - c.mean()) / len(c))
                rows.append({"field": col, "level": str(level), "arm": arm,
                             "n_treat": len(t), "n_control": len(c),
                             "lift": diff, "se": se, "p_raw": p})
    seg = pd.DataFrame(rows)
    # Holm correction across ALL the segment tests, not within each field
    seg["p_holm"] = multipletests(seg["p_raw"], method="holm")[1]
    return seg


def heterogeneity_tests(df):
    """Does the email effect differ between segments? Likelihood-ratio test of
    arm x field interaction in a logistic regression, one field at a time.
    This is the right test for 'does the effect vary', unlike comparing
    significance of separate segment results."""
    rows = []
    for arm in ARMS:
        sub = df[df.segment.isin([arm, CONTROL])].copy()
        sub["treated"] = (sub.segment == arm).astype(int)
        for col in ["newbie", "channel", "zip_code", "history_segment"]:
            base = smf.logit(f"conversion ~ treated + C({col})", sub).fit(disp=0)
            full = smf.logit(f"conversion ~ treated * C({col})", sub).fit(disp=0)
            lr = 2 * (full.llf - base.llf)
            dof = full.df_model - base.df_model
            rows.append({"arm": arm, "field": col, "lr_stat": float(lr),
                         "p_raw": float(stats.chi2.sf(lr, dof))})
    het = pd.DataFrame(rows)
    het["p_holm"] = multipletests(het["p_raw"], method="holm")[1]
    return het


def make_figures(df, res, seg):
    os.makedirs(os.path.join(ROOT, "figures"), exist_ok=True)
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False,
                         "axes.spines.right": False})

    # Figure 1: conversion rate by arm, with 95% Wilson intervals
    fig, ax = plt.subplots(figsize=(6, 4))
    arms = [CONTROL] + ARMS
    for i, arm in enumerate(arms):
        sub = df[df.segment == arm]
        x, n = sub.conversion.sum(), len(sub)
        lo, hi = proportion_confint(x, n, method="wilson")
        ax.bar(i, 100 * x / n, color=COLOURS[arm], width=0.55)
        ax.errorbar(i, 100 * x / n, yerr=[[100 * (x / n - lo)], [100 * (hi - x / n)]],
                    color="black", capsize=4, lw=1)
        ax.text(i, 100 * hi + 0.03, f"{100 * x / n:.2f}%", ha="center", va="bottom")
    ax.set_ylim(0, 1.7)
    ax.set_xticks(range(3))
    ax.set_xticklabels(["No email\n(control)", "Mens email", "Womens email"])
    ax.set_ylabel("Customers who bought within 2 weeks (%)")
    ax.set_title("Conversion rate by group (95% intervals)")
    fig.tight_layout()
    fig.savefig(os.path.join(ROOT, "figures", "fig1_conversion_by_arm.png"), dpi=150)
    plt.close(fig)

    # Figure 2: bootstrap distribution of the lift, with the MDE marked
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.6), sharex=True, sharey=True)
    for ax, arm in zip(axes, ARMS):
        boot = 100 * res[arm]["conversion"]["_boot"]
        ax.hist(boot, bins=50, color=COLOURS[arm], alpha=0.85)
        ax.axvline(0, color="black", lw=1)
        ax.axvline(100 * MDE, color="black", lw=1, ls="--")
        ax.set_title(arm.replace(" E-Mail", " email") + " minus control")
        ax.set_xlabel("Lift in conversion (percentage points)")
    axes[0].set_ylabel("Bootstrap resamples")
    axes[0].text(100 * MDE, axes[0].get_ylim()[1] * 0.92, " target lift\n (0.3 pp)", fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(ROOT, "figures", "fig2_bootstrap_lift.png"), dpi=150)
    plt.close(fig)

    # Figure 3: segment lifts. Points that survive Holm correction are filled.
    fig, axes = plt.subplots(1, 2, figsize=(10, 6), sharey=True)
    labels = seg[seg.arm == ARMS[0]].apply(
        lambda r: f"{r.field}: {r.level}".replace("$", r"\$"), axis=1).tolist()  # $ would start math text
    for ax, arm in zip(axes, ARMS):
        s = seg[seg.arm == arm].reset_index(drop=True)
        y = np.arange(len(s))[::-1]
        ax.errorbar(100 * s.lift, y, xerr=100 * 1.96 * s.se, fmt="none",
                    ecolor="#999999", lw=1)
        keep = s.p_holm < 0.05
        ax.scatter(100 * s.lift[keep], y[keep], color=COLOURS[arm], s=40, zorder=3)
        ax.scatter(100 * s.lift[~keep], y[~keep], facecolors="white",
                   edgecolors=COLOURS[arm], s=40, zorder=3)
        ax.axvline(0, color="black", lw=1)
        ax.set_title(arm.replace(" E-Mail", " email") + " minus control")
        ax.set_xlabel("Lift (percentage points)")
    axes[0].set_yticks(np.arange(len(labels))[::-1])
    axes[0].set_yticklabels(labels, fontsize=8)
    fig.suptitle("Segment lifts with unadjusted 95% intervals (filled = still significant after Holm correction)",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(ROOT, "figures", "fig3_segment_lifts.png"), dpi=150)
    plt.close(fig)

    # Figure 4: spend per customer by arm. Spend is mostly zeros, so the
    # intervals come from a bootstrap, using its own generator so the other
    # results are not affected.
    boot_rng = np.random.default_rng(SEED)
    fig, ax = plt.subplots(figsize=(6, 4))
    for i, arm in enumerate(arms):
        spend = df.loc[df.segment == arm, "spend"].values
        means = [boot_rng.choice(spend, len(spend)).mean() for _ in range(2000)]
        lo, hi = np.percentile(means, [2.5, 97.5])
        ax.bar(i, spend.mean(), color=COLOURS[arm], width=0.55)
        ax.errorbar(i, spend.mean(), yerr=[[spend.mean() - lo], [hi - spend.mean()]],
                    color="black", capsize=4, lw=1)
        ax.text(i, hi + 0.04, f"${spend.mean():.2f}", ha="center", va="bottom")
    ax.set_ylim(0, 1.9)
    ax.set_xticks(range(3))
    ax.set_xticklabels(["No email\n(control)", "Mens email", "Womens email"])
    ax.set_ylabel("Average spend per customer ($)")
    ax.set_title("Spend per customer by group (bootstrap 95% intervals)")
    fig.tight_layout()
    fig.savefig(os.path.join(ROOT, "figures", "fig4_spend_by_arm.png"), dpi=150)
    plt.close(fig)


def main():
    df = load()
    results["checks"] = data_checks(df)
    results["power"] = power_check(df)
    results["arms"] = {}
    for arm in ARMS:
        results["arms"][arm] = {"conversion": compare_conversion(df, arm),
                                "secondary": compare_secondary(df, arm)}
    seg = segment_checks(df)
    results["segments"] = {
        "tests_run": int(len(seg)),
        "raw_p_below_0.05": int((seg.p_raw < 0.05).sum()),
        "holm_p_below_0.05": int((seg.p_holm < 0.05).sum()),
        "expected_false_positives_at_0.05": float(0.05 * len(seg)),
        "table": seg.round(6).to_dict(orient="records"),
    }
    het = heterogeneity_tests(df)
    results["heterogeneity"] = het.round(6).to_dict(orient="records")
    make_figures(df, results["arms"], seg)

    # Drop the raw bootstrap arrays before saving
    for arm in ARMS:
        results["arms"][arm]["conversion"].pop("_boot")
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    with open(os.path.join(ROOT, "results", "results.json"), "w") as f:
        json.dump(results, f, indent=2, default=str)
    print(json.dumps({k: v for k, v in results.items() if k != "segments"}, indent=2, default=str))
    s = results["segments"]
    print({k: v for k, v in s.items() if k != "table"})
    print(het.round(4).to_string())


if __name__ == "__main__":
    main()
