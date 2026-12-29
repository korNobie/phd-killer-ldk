# Offline JSON checker
Pass a list of records, each with unique id and kind. Decimal inputs are JSON strings (so printed precision is preserved), not floats. Reported values are rounded to their last displayed decimal, inclusive conservative tie endpoints. The source auditor must establish exact inputs and assumptions separately. Script supports:
- ratio_percent: numerator, denominator (exact), reported (rounded)
- relative_change_percent: before, after (exact), reported; signed change 100*(after-before)/before
- exact_ratio: numerator, denominator, reported; same compatible units established before entering, e.g. mV/mA = Ω
- grim: n, mean, eligible (true only for unweighted integer one-item data with correct n); unknown/ineligible → NOT_APPLICABLE
- mean_median_sd: mean, median, sd; same_population=true only for same unweighted observations and conventional SD. Necessary condition only; overlap does not establish actual sample existence.
- mann_whitney_extreme: n1,n2,reported, independent_untied_exact_two_sided=true only for declared exact usual two-sided test and observed extreme U=0 or maximum; no tied/asymptotic/adjusted substitution.
- exact_difference: a,b,reported; exact a−b in same units
- threshold_counterfactual: reported_a, reported_b, corrected_a, corrected_b (exact, already validated); threshold; direction "ge" or "le". A−B threshold; checks explicit corrected threshold only, not physical/causal inference.
- prior_graph: edges list of [parent,child], strict_prior=true only for declared strict chronology with unique identities; cyclic graph impossible as documented, never proof of fabrication.
- z_pvalue: statistic (rounded), reported (rounded), tails (1 or 2), eligible=true only for normal-tail convention, fixed test family and no adjustments. For one-sided negative z use direction encoded by supplying a signed z with positive-direction alternative. Numerical tolerance limited.
All unsupported/malformed records are HOLD_INPUT; NOT_APPLICABLE is not PASS. Output is JSON with per-record status and detail, denominator conserved. Does not calculate p-values for all tests, extract PDFs or images, assess author intent, or infer a paper verdict.
- t_pvalue: as z_pvalue, plus df (positive integer ≤10000). Numeric regularized beta tail, no interval certification; use tails 2 or signed statistic with right-tail alternative for 1.
- f_pvalue: df1, df2 (positive integers ≤10000); tails=1 (right tail), otherwise same p-value fields. p-value relation can be rounded (default), lt, or gt; source must explicitly supply the relation and raw statistic rounded precision. Boundary near numeric guard is HOLD_NUMERIC.
