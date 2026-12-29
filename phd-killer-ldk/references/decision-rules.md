# Separate three axes
## Evidence status (claim-level)
SUPPORTED_AT_SCOPE: reproduced under registered conditions; not wholesale endorsement.
CONFIRMED_CONTRADICTION: exact source, valid method, independent corroboration and nonoverlapping admissible results.
CONDITIONAL_INCONSISTENCY: depends on unverified interpretation, sample size, rounding, model or other assumption.
METHOD_LIMITATION: analysis does not establish wider conclusion (including circular validation or unmatched baseline); not necessarily a numerical error.
EVIDENCE_GAP: necessary records unavailable, ambiguity prevents a verdict.
IDENTITY_HOLD or UNEXECUTED: do not attribute / test not performed.
NO_FINDING_IN_SCOPE: no material issue among executed checks; not proof of authenticity.

## Impact, independent from evidence status
I0 unchanged: ancillary typo/local arithmetic with corrected claim still robust; show recalculation and independent corroboration.
I1 local error: correction affects a table, unit, parameter or method reproducibility; main claim remains supported by genuinely independent evidence.
I2 material weakness: correction/alternative changes uncertainty, comparator fairness or applicability; headline support weakened or missing.
I3 conclusion-changing: prespecified material claim no longer supported (e.g. significance or required margin lost), or is contradicted (e.g. direction reverses). explicitly distinguish unsupported vs contradicted; multiple corrections may interact.
IX indeterminate: no valid counterfactual or source data to assess effect. Never infer I0 merely because impact isn't resolved.

## Provenance
P0 no issue observed within checked scope. P1 unresolved records or discrepancies; request exact authorized source if needed. P2 independently corroborated incompatible source/metadata/data patterns, requiring human source review; include realistic benign alternative and test. P3 reported final authoritative finding, exact cited record and scope only. Do not use heuristic anomaly scores, missing data, suspicious-looking plots, or consensus of AI as proof of fabrication. Honest major error can invalidate a paper. Absence of a visible inconsistency is not proof of honest data; no person-level label.

## Conclusion counterfactual
Freeze C, comparator, sign/threshold and dependency graph before correction.
Use all relevant confirmed corrections jointly, retaining uncertainty and correlation. Recompute the same claim without tuning. If the admissible corrected values all satisfy C and independent support remains, unchanged at scope. If all violate the registered threshold, the specific threshold claim fails; if sign flips under all admissible values, direction contradicted. If the interval straddles it, HOLD. If no valid corrected evidence, unsupported/indeterminate rather than contrary. Two individually benign corrections may be jointly material.
Example: recorded A=62%, B=50%, A−B≥10 pp. Correct A→60.5% alone gives10.5; B→51.5 alone gives10.5; joint gives9, threshold fails (direction remains positive).

## Paper report
Separate findings, materiality, positive controls, and unavailable evidence. State the denominator: papers and claim IDs frozen, exact access, executed, eligible, HOLD, unrun, not applicable; never score only completed successes. Cite source page/section/figure/table/equation and version DOI. Record what the checker actually evaluated, not merely votes. Severity does not imply attribution to any particular author. For suspect panels or data provenance, report the specific conflicting artifacts and preservation needs, not personal conclusions. COPE distinguishes major honest error from misconduct; the ORI definition has jurisdiction-specific requirements. Formal institutional findings require actual record, not extrapolation. See benchmark sources.
