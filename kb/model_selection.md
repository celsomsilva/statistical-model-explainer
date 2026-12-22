# Model Selection

## AIC (Akaike Information Criterion)

- AIC balances fit and model complexity. A single AIC value cannot establish model quality.
- Compare models fitted to the same observations and response with comparable likelihoods. Lower AIC favors a model among those candidates.

## BIC (Bayesian Information Criterion)

- BIC uses a penalty that depends on sample size. Lower BIC favors a model among comparable candidates.
- Compare AIC with AIC and BIC with BIC. The two criteria can favor different models.

## LogLik (Log-Likelihood)

- Higher log-likelihood indicates a closer fit to the observed data under comparable likelihoods. It carries no penalty for additional parameters.
- When comparing linear mixed models with different fixed effects, fit each model by maximum likelihood (ML) on the same data.
