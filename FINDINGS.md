# Two-stage review selection: lower score error, more false tie-breaks

This is a finite authored diagnostic after Tommaso Bondi’s 2019 NET working paper. It is not a reproduction of Goodreads or Book Marks data, a field experiment, or a result about the unread final journal version.

## Main finding

On the 1,215 prespecified cases with informed purchase and outcome-dependent review response, post-stratifying panel responses by an observed affinity stratum reduced mean absolute product-score error from **0.0842838 to 0.0414186 stars**. The mean difference was **−0.0428652 stars**: 1,020 cases had lower error, 195 tied and none had higher error, using exact rational arithmetic.

That score improvement did **not** improve ranking. The ordinary panel estimate made 108 wrong ranking claims; calibration made 162. Every one was a false strict distinction between products with the same population mean. Neither method reversed a genuinely strict population ranking in this primary grid. The paired comparison has **0 ranking fixes and 54 losses**. Small residual differences can create a strict recommendation even when average numeric error is lower. A useful review application should expose that distinction rather than hide it behind a single accuracy number.

These 1,215 rows contain **405 distinct panel worlds repeated over three price gaps**. Prices affect purchase-stage outcomes but do not enter the panel score calculation. The original census remains intact; these are not 1,215 independent observations. There is no population confidence interval or significance claim.

## What the standard bounds established

Using only response mass, observed star sums and the declared [1,5] support, the standard missing-rating bounds made 810 decisions out of 5,670 cases, with no wrong decisions. **All 810 were full-response cases.** The bounds made no ranking under any incomplete-response mechanism in this grid. Their coverage property is a mathematical invariant, not a new empirical method, and their abstention rate makes them unsuitable as evidence of an across-the-board practical improvement.

The oracle response-propensity calculation recovers the population mean where every type has positive response. That is an equality control using unavailable true propensities. It is undefined when positive-mass types cannot respond; those cases remain visible. Calibration also fails when an observed stratum has no respondents. No missing-support case is silently filled with an oracle value.

## Full census and controls

All 5,670 frozen combinations were evaluated: five quality gaps, nine taste-amplitude pairs, three taste-dependence models, three price gaps, seven response mechanisms and two purchase regimes. Six score calculations distinguish population truth, purchaser means, voluntary purchaser reviews, randomized-exposure respondent means, feasible stratum calibration and oracle inverse-response weighting.

The randomized exposure panel is an **expectation-level intervention** over a known finite population. There is no finite-panel sampling noise, recruitment budget or invitation-cost experiment. The affinity stratum and response mechanisms are authored. Their real-world availability and transportability have not been established.

The positive and negative response mechanisms each had 405 lower-error primary cases. The extremity mechanism had 210 lower and 195 tied cases. Calibration retained nonzero absolute error in 1,026 primary cases. Removing between-stratum distortion does not remove outcome-dependent nonresponse within each stratum.

## Verification and chronology

Protocol commit `f507b9d` preceded runner implementation and all scored outcomes. The runner and independent scalar checker were committed separately. Invariant preflight commit `ca7346a` preceded the first complete run, committed at `ffa7c0a` before outcome analysis. The first preflight failure was retained privately: its support-hole test wrongly expected both products to lose positivity, while the specified first product did not. The fixture assertion was corrected; protocol, response model and scoring were unchanged.

The independent checker does not import the runner. It reconstructs all 16 consumer-type contributions per case and both products’ weights, ratings, purchase probabilities, response probabilities, observed stratum totals, scores, intervals, ranks and summaries with exact fractions. The observation-only calibration API was checked for access to hidden inputs. Eleven scientific files are sealed.

A complete fresh CPU run and independent check passed. Cases, summary, terminal and independent-validation output are byte-identical. Started-head and timing metadata intentionally differ. No GPU/model service was used; the existing Mert run was left intact.

## Source boundary

The complete historical 2019 working paper, all 22 figures and nine tables were read. Its purchase-selection and writing-selection distinction motivates the extension. Its source-version notation and arithmetic cautions are recorded in the reading notes; this project neither silently copies inconsistent printed numbers nor claims to correct the current journal article. No original empirical dataset or scraping code was acquired. Source PDF and extracted text remain private.

## Application direction

Build a selection desk that makes the population → buyers → reviewers path visible, lets a reader compare ordinary and calibrated panel scores, and shows false tie-breaks alongside the lower average error. Include oracle labels, missing-support failures, conservative interval abstention, complete saved-case inspection and a separate exportable review note. The website is now implemented locally as Review Split; public repository/hosting and final checks remain pending.
