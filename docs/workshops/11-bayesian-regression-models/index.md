# Bayesian Mixed Effects Models with brms for Linguists

<div class="session-meta" markdown="1">

| Field | Details |
| --- | --- |
| Date | 12 November 2025 |
| Time | 14:00 - 15:30 |
| Location | House of Prominence, Attic (Top floor), Luxemburger Str. 299, Cologne |
| Speaker | Job Schepens, Project S, CRC 1252 |
| Prerequisites | No formal prerequisites listed on this page. |
| Materials status | Workshop materials and references are available below. |
| Slides / recording | [Rendered HTML modules (`01`–`04`) on `brms-ws`](https://jobschepens.github.io/brms-ws/01_setting_priors.html) · [GitHub repository](https://github.com/jobschepens/brms-ws) |

</div>

## Workshop Summary

This workshop covers the fundamentals of **Bayesian mixed effects modeling using brms**, with a focus on two common psycholinguistics experiments:

1. **Reaction Time (RT) data** — continuous response times (log-transformed)
2. **Grammaticality Judgments** — binary acceptability judgments (logistic regression)

We will learn how to specify domain-specific priors, validate them with prior and posterior predictive checks, and interpret Bayesian mixed effects models. The workshop emphasizes practical implementation in R and understanding the Bayesian workflow.

## Learning Objectives
- Understand how to set domain-specific priors instead of using defaults
- Validate priors with prior predictive checks
- Fit mixed effects models with brms
- Assess model adequacy with posterior predictive checks
- Interpret posterior distributions and credible intervals
- Understand hyperpriors and regularization of random effects

## Core Topics (60-75 min)

1. **Setting Priors in brms** 
   - Flat, weakly informative, and regularizing priors
   - Hyperprior standard deviations for random effects

2. **Prior Predictive Checks** 
   - Validating prior assumptions before model fitting

3. **Posterior Predictive Checks** 
   - Assessing model adequacy after fitting


## For Later Discussion
- Sensitivity analysis with different priors
- Convergence diagnostics (Rhat, ESS, mcmc_plot, mcmc_dens_overlay)
- Inference with hypothesis() and ROPE
- Model comparison with Bayes Factors and LOO cross-validation
- Other dependent variable types (count, ordinal, bounded)

## Materials & Resources

**Full workshop materials:** [brms-ws GitHub repository](https://github.com/jobschepens/brms-ws) (includes Docker, Binder, and VS Code Dev Container setup)

**Rendered HTML tutorials:**

- **Module 1 — Setting Priors:** [Reaction times (`01_setting_priors.html`)](https://jobschepens.github.io/brms-ws/01_setting_priors.html) · [Grammaticality (`01_setting_priors_gram.html`)](https://jobschepens.github.io/brms-ws/01_setting_priors_gram.html)
- **Module 2 — Prior Predictive Checks:** [Reaction times (`02_prior_predictive_checks_rt.html`)](https://jobschepens.github.io/brms-ws/02_prior_predictive_checks_rt.html) · [Grammaticality (`02_prior_predictive_checks_gram.html`)](https://jobschepens.github.io/brms-ws/02_prior_predictive_checks_gram.html)
- **Module 3 — Posterior Predictive Checks:** [Reaction times (`03_posterior_predictive_checks_rt.html`)](https://jobschepens.github.io/brms-ws/03_posterior_predictive_checks_rt.html) · [Grammaticality (`03_posterior_predictive_checks_gram.html`)](https://jobschepens.github.io/brms-ws/03_posterior_predictive_checks_gram.html)
- **Module 4 — Comparing Priors (Sensitivity Analysis):** [Reaction times (`04_comparing_priors_rt.html`)](https://jobschepens.github.io/brms-ws/04_comparing_priors_rt.html)

**References:**
- [brms documentation](https://paul-buerkner.github.io/brms/)
- [Stan prior choice recommendations](https://github.com/stan-dev/stan/wiki/Prior-Choice-Recommendations)

## Related
- See the [Winter 2025-26 schedule](../../agenda/winter-2025-26-schedule.md) for context.

---

[← Back to Workshop Overview](../index.md)
