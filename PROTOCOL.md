# Prospective protocol: two-stage review selection

Frozen before implementation or scored outcomes, December15,2026. All calculations are exact finite-population expectations, not samples from a real review platform. Read source: Bondi2019NETWorkingPaper19-09; no claim about unread2023/2025versions.

## Authored population and observations

Two products have population mean stars Q1=3+d/2,Q2=3−d/2, d∈{−1,−1/2,0,1/2,1}. Taste amplitudes s1,s2 independently range{1/4,3/4,5/4}. Each consumer type(a,b) uses a,b∈{−1,−1/2,1/2,1}, marginal probabilities{1/8,3/8,3/8,1/8}. Joint distributions: independent; common=(independent+diagonal)/2; opposed=(independent+antidiagonal)/2. Each is zero-mean marginally. Ratings r1=Q1+s1*a,r2=Q2+s2*b remain in[1,5], no clipping. Observed pre-exposure stratum z=negative/positive sign of a has known invitation mass1/2 in each group. This is an authored genre-affinity proxy, not an inferred Goodreads feature.

Prices P1=1+g/2,P2=1−g/2, g∈{−1/2,0,1/2}. Informed purchase selects max(r_i−P_i), splitting ties1/2. Random purchase chooses each with probability1/2 independent of taste. After purchase, voluntary review response follows the function below. The separate randomized exposure panel invites every type to rate each product with the same population weights: an expectation-level intervention, not a finite-budget field trial. Response is selective even on this panel. No MonteCarlo/standarderrors or audit-budget benefit claim.

## Seven fixed response mechanisms

For each product and its own star rating r:
- complete:1.
- stratum:3/4 if z positive,1/4 otherwise (MAR conditional on measured stratum; constructed calibration control).
- extremity:3/4 if r≤2 or r≥4,1/4 otherwise.
- positive:1/4+(r−1)/8.
- negative:3/4−(r−1)/8.
- support_hole:3/4 if r≥3,0 otherwise.
- silent:0.

The three extremity/positive/negative mechanisms are primary MNAR cases. Support-hole/silent are explicit failures of positivity or observation and cannot be silently dropped or filled with an oracle answer.

## Six score calculations and interval decisions

1. buyer_mean: mean stars among all purchasers, before writing selection.
2. voluntary_mean: mean stars among purchasers who respond.
3. panel_mean: mean stars among randomized-exposure panel respondents, ignoring stratum. This is the principal simple control.
4. calibrated: compute each stratum’s panel respondent mean, then weight by invitation stratum mass1/2. If either stratum has no responding mass, return null. Feasible inputs: invitation stratum masses, responding masses and observed star sums only.
5. oracle_response: inverse true response-propensity weighted panel mean. Only defined if all positive-mass types have positive response. Uses hidden true propensities and is labeled oracle/equality control; no methodological gain claim.
6. population: full-population mean stars, evaluation truth only.

Never pass unobserved stars, latent tastes/dispersion/quality or true propensities to the feasible calibrated function. Runner must expose a small observation-only function and independent checker must validate the information boundary.

For each product, panel response mass m and observed star sum t imply the standard missing-rating interval[t+(1−m),t+5(1−m)]. These are partial-identification bounds given[1,5], not sampling confidence intervals or a new bound. Strictly rank1above2 only if lower1>upper2, and conversely. Certify tie only when both intervals collapse to the identical point. Otherwise abstain/null. Show coverage separately from wrong-rank rate. Guaranteed bound coverage is an invariant, not empirical progress.

## Census and primary endpoint

All5 quality gaps ×9amplitude pairs ×3dependence models ×3price gaps ×7response mechanisms ×2purchase regimes =5670saved cases, in this nested order. IDs encode all parameters, no hand-picked outcomes. Primary subset: informedpurchase and extremity/positive/negative response =1215cases. Primary endpoint: mean across cases of (calibrated mean absolute error over two products − panel_mean mean absolute error), in star units. Exact lower/tie/higher counts, with ties exactly equal in rational arithmetic. No claim of universal improvement anticipated. Report all primary cases and mechanism/dependence breakdowns, not only favorable groups.

Secondary: each score’s absolute error, strict/tie ranks, decision coverage and wrong decisions, plus buyer→voluntary and voluntary→panel distortion. True ties count as wrong strict claims if a score produces a strict rank. Null scores are abstentions and excluded only from their own conditional error denominator; retain total5670 denominator for coverage. Do not compare an abstaining rule to full coverage as if equal utility. Report all cases and positivity failures. No populationCI/significance or empirical consumer inference.

## Validation and presentation gates

Before first scoring: commit this protocol; implement runner and independently derived stdlib scalar checker without importing runner; syntax and invariant-only preflight; verify source gate/hash. Use fractions for all scientific operations, serialize numerator/denominator plus a convenience float for rendering. Preserve exact rational outcomes; report floats only as derived views.

Preflight checks:16type weights sum1 and marginalmeans0 for all3jointmodels; stars within[1,5]; ties split exactly; response functions within[0,1]; observation-only calibration reads no hidden inputs; fullresponse panel/calibrated/oracle equal population; positive oracle reconstructs truth; standard bounds include truth; missing support yields undefined oracle; silent means undefined scores and[1,5]bounds. Include the source’s±1/±2discretechoice example as a separately labeled arithmetic fixture, with a version-specific note that its printed variance1/4is not copied as truth. This fixture is not part of5670census and does not establish a paper correction.

First complete run must retain terminal state and hashes, with any FIRST_FAILURE preserved. Independent checker verifies every saved case, type weight, response/purchase contribution, score, bound, rank and primary summary using a separately derived implementation. Seal protocol/runner/checker/sourcegate/firstoutputs; complete fresh repeat and independent check before publication. CPU only; do not interfere with existing Mert MPS run. No Gmail/outreach. Website must show useful source-bound inspection/export, uncertainty and adversarial cases. No rawsourcePDF or private execution history in public release.
