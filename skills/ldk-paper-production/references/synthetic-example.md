# Worked example: a synthetic screening experiment

This is an invented teaching fixture, not a reproduction of any published research or a claim about a physical system. No external data or project record is used.

## Fixed population
A screening rule is evaluated against 60 predeclared synthetic labels: 15 adverse cases and 45 normal cases. The implemented rule flags 12 adverse cases, misses 3 adverse cases, correctly clears 34 normal cases and incorrectly flags 5 normal cases. Six normal cases are not executed. Keep all 60 registered case IDs; distinguish a missing execution from a wrong prediction.

- Correct decisions: 46/60 = 76.7% of the registered population, with 6 unevaluated cases.
- Evaluated-only agreement: 46/54 = 85.2%, reported alongside, never in place of, the registered-population count.
- Adverse-label detection: 12/15 = 80%; three missed adverse cases remain visible.
- These are synthetic label-agreement calculations, not an estimate of field or measurement accuracy. Check how labels were generated before claiming even synthetic discrimination.

## A passing-looking metric can be vacuous
Suppose a separate closure policy is tested on 20 closure-eligible and 10 ineligible synthetic cases. A policy that always refuses closure records zero false closures, but also zero correct positive closures out of 20. A claim that this demonstrates safe and successful closure would be unsupported. Preserve the positive-control failure and compare against the always-refuse baseline.

## Make the numerical result readable
A claim that an intervention consumes less energy needs matched system, load and observation window. For a constant-power synthetic example, 3 W over 5 s gives 15 J and 2 W over 10 s gives 20 J. Lower power alone is not lower energy. Report the actual metric and conditions, then test a matched window or explain why it cannot be matched.

## Claim and next test
A defensible abstract reports the synthetic screening method, the full fixed population, the 46 correct decisions, the six unexecuted cases, and the limitations. It does not claim physical prediction accuracy or validated closure. A defensible conclusion identifies the next cheapest discriminating test: an independently generated holdout and positive closure controls under the same registered decision criteria.

Ask a cold reader to explain which output changed and how it was measured. Ask an evidence reviewer to recompute the three denominators, reproduce an adverse case and identify an independent holdout. A separate rendering check establishes that the exact release PDF displays the evidence correctly, not that the experiment has been independently replicated.
