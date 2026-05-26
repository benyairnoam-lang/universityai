# Regression Tools Catalog

This document is the single source of truth for regression tool purpose and usage policy.

## Runtime-Active Tools

1. `regression_calculator`
- Purpose: quick simple linear regression coefficients and SSE/SSR/SST/R2.
- Use when: you need a short computational check.
- Avoid when: you need full inferential output.

2. `anova_helper`
- Purpose: compute one-way ANOVA table core values and F statistic.
- Use when: solving ANOVA table exercises step by step.
- Avoid when: you need p-value-driven post-hoc analysis.

3. `hypothesis_test_helper`
- Purpose: compute one-sample t statistic from summary values.
- Use when: t-test walkthrough questions.
- Avoid when: model-level regression inference is needed.

4. `simple_linear_regression`
- Purpose: full single-predictor regression analysis with intervals and tests.
- Use when: full solution for one predictor.
- Avoid when: there are multiple predictors.

5. `multiple_linear_regression`
- Purpose: full multiple regression analysis.
- Use when: question has two or more predictors.
- Avoid when: single predictor only.

6. `correlation_test`
- Purpose: hypothesis test for Pearson correlation.
- Use when: question asks if correlation is statistically significant.
- Avoid when: asked to build a predictive model.

7. `one_way_anova`
- Purpose: one-way ANOVA with p-value and decision.
- Use when: compare means across 3+ groups.
- Avoid when: design is blocked/two-way.

8. `regression_assumption_checks`
- Purpose: diagnostics for normality, residual behavior, VIF, heteroscedasticity.
- Use when: validating regression assumptions after model fit.
- Avoid when: only a quick slope/intercept answer is needed.

9. `lsd_posthoc`
- Purpose: pairwise LSD comparisons after ANOVA.
- Use when: ANOVA is significant and you need to locate group differences.
- Avoid when: ANOVA has not been established first.

10. `randomized_block_anova`
- Purpose: ANOVA for randomized complete block design.
- Use when: data is organized as blocks x treatments.
- Avoid when: design is not blocked.

11. `two_way_anova_fixed`
- Purpose: balanced two-way ANOVA with interaction.
- Use when: two factors with balanced replications.
- Avoid when: data is unbalanced or has missing cells.

12. `build_hypothesis_testing_planner_wit`
- Purpose: generate a structured step-by-step hypothesis-testing plan.
- Use when: student needs planning/template before numeric computation.
- Avoid when: you already have all numbers and need direct statistical computation.

## Machine-Readable Specs

All formal tool contracts are under:

- `courses/regression/tools/contracts/*.input.schema.json`
- `courses/regression/tools/contracts/*.output.schema.json`
- `courses/regression/tools/tools_registry.json`
