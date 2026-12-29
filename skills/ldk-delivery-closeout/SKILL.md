---
name: ldk-delivery-closeout
description: "Evidence-based delivery closeout and quality assurance: verify the exact final version of code, documents, presentations, scientific simulations and experiment designs against fixed acceptance criteria. Use for end-to-end testing, regression checks, reproducibility audits, artifact verification, handoffs, and before reporting completion after revisions. Distinguish implementation, execution, verification, scientific validity, and delivery; skip trivial replies and one-step low-risk edits. Supplement relevant domain checks."
license: MIT
metadata:
  author: korNobie
  version: "1.0.0"
---

# Delivery Closeout

Use one proportionate delivery pass. Reuse the existing task contract and applicable domain checks. Do not rerun a satisfied check or create a duplicate report merely to follow this workflow. Preserve stricter acceptance criteria and authorization boundaries.

## Six checks

1. **Freeze the requested outcome and source identity.** Identify the useful final artifact, non-goals, controlling inputs and component versions, target environment, and observable acceptance criteria. Preserve original inputs. Resolve material conflicts before claiming completion; a filename mismatch alone does not prove a defect.
2. **Make a useful artifact early.** Complete one core user path, representative finished page or slide, evidence-backed claim, or testable experiment decision before expanding polish. Show it when useful and describe partial work accurately. A plan, harness, successful build, or passing unit test is not a substitute for the requested result.
3. **Connect claims to evidence.** For each material claim, retain the source/result location, calculation or transformation, applicable criterion, observed result, and supported conclusion. Distinguish supplied evidence from fresh execution. Keep implementation correctness, accuracy, uncertainty coverage, feasibility, and real-world validation separate. Reuse existing task records; a separate report is optional.
4. **Inspect the actual result under relevant use conditions.**
   - Code: execute the core end-to-end user path on the requested runtime and version. Build, import, and unit success alone cannot establish end-to-end behavior. Respect stricter platform and domain checks.
   - Documents and presentations: inspect the final rendered pages or slides and relevant editable structure. Check layout, figures, units, citations, legibility, requested content, and factual statements. A rendering pass does not establish factual accuracy; text extraction alone does not establish visual quality.
   - Experiment design: as applicable, check the estimand or decision, experimental unit, controls, randomization or blocking, independent replication, measurement uncertainty, and executable decision rule. Label proposed, executed, and validated work separately. Never invent observations.
5. **Review and repair within scope.** For consequential or multi-part work, obtain a bounded independent review when available. Give the reviewer the task, exact inputs or artifact, and fixed criteria without leading answers or earlier diagnoses. Additional reviews sharing a model, data, or method are not independent empirical evidence. Retain adverse results, expected and observed behavior, commands or test records, repairs, and retest results. Retry for a diagnostic reason, not to obtain a preferred score. Recheck affected criteria after a repair. Do not weaken criteria, discard failed or unexecuted cases, or loop over unchanged evidence. Stop when acceptance is established, essential input is missing, or an agreed resource limit is reached.
6. **Deliver the exact verified version.** Match the delivered artifact to the inspected bytes, immutable version, or commit. Use a digest when identity could drift; a digest verifies identity, not correctness or authority. Recheck affected criteria after material edits. Verify the attachment or link and recipient access when supported. Report the result, checks actually performed, and material gaps. Do not expose unnecessary sensitive data in reusable examples or delivery records.

## Revision handling

Reuse current evidence for unchanged dependencies. Mark affected checks `STALE` after an edit. Re-execute the changed user path and dependent checks, then reopen the saved result. Preserve previous failures. A missing target environment holds only claims that depend on it. A substituted reviewer, self-check, or empty test population cannot satisfy a required independent review.

## Status vocabulary

Assign status per material check rather than by association:

- `PASS`: the applicable check ran on the identified version and met its fixed criterion.
- `FAIL`: observed evidence violates the fixed criterion.
- `UNKNOWN`: evidence is missing, conflicting, or inconclusive.
- `UNEXECUTED`: a required check has not run, including an unavailable target environment.
- `STALE`: prior evidence no longer covers the changed artifact or dependency.

Do not report overall completion with a critical `FAIL`, `UNKNOWN`, `UNEXECUTED`, or `STALE` check. A useful partial artifact may still be delivered if its remaining gate is explicit. Keep resolved failures in task-local records; aesthetic or unrelated scores cannot cancel correctness failures.

## Workflow evaluation

When evaluating this workflow, preserve elapsed time, time to first useful artifact, failure/retry history, and observable token, call, or cost measurements. Mark unavailable values unknown. Do not derive model cost from CPU time or output length. Label synthetic smoke tests and narrow development examples as such. Do not infer model superiority, benchmark completion, or real-world qualification from skill installation or unit tests.
