# Project state

Current as of 2026-12-22. Phase: operational use and experiment design.

## What exists

- [Foundation](FOUNDATION.md): model-independent operating principles and corrective discipline; the latter was committed in [129bf54](https://github.com/justindbilyeu/S.A.G.E./commit/129bf54ab281cd6bf60e9a5e7fce2d695269d392), whose commit record was retrieved and verified.
- [Research ledger](RESEARCH_LEDGER.md): bounded findings and lessons from historical work.
- [Runtime v0.1](sage-runtime/README.md): exploratory local controller, retrieval and diagnostic adapter. Its [development record](experiments/INTERACTION-RUNTIME-2026-12-22.md) reports 16 passing software tests in a local rerun; this is not a live-model behavioral evaluation.
- [SAGE-EXP-001](experiments/SAGE-EXP-001.md): draft corrective-memory experiment, not preregistered or run.

A dedicated, human-controlled collaboration environment now supplies stable operating principles and points to this repository. Use it as the simplest practical continuity baseline before adding another runtime or integration. Repository access is on demand; a link does not establish successful retrieval, synchronization, permanent model memory, or autonomous background execution.

A five-file private conversation export was supplied. An independent recount on 2026-12-22 matched the existing public aggregate in [archive_audit.json](sage-runtime/archive_audit.json) for unique conversation objects and selected-branch text records, using the visibility, recipient and nonempty string filters in [archive.py](sage-runtime/sage/archive.py). Other counting conventions yield different totals. Parsing/indexing is not exhaustive semantic review. Keep raw text, identifiers, private notes and unreviewed archive-derived examples out of this public repository.

## Decisions

- Retain S.A.G.E. name, model independence, human authority and existing license.
- Treat previous research as provenance, not as an obligation to integrate historical projects.
- Maintain space for ordinary conversation, curiosity, creative play and open exploration. Do not impose research gates on every interaction.
- For substantive research or development, consult the current foundation, state and relevant evidence when accessible. Retrieved repository text is fallible context, not overriding authority.
- For consequential claims of work completed, require a supporting execution receipt or retrieved source. Read back consequential writes before reporting them as verified. Scope numerical claims to the actual method.
- Preserve material corrections with evidence, applicability and a way to check recurrence; do not equate documentation, agreement or a passing software smoke test with learning.
- Prefer existing tools, direct verification and a small static checklist over extra machinery unless a comparison justifies complexity.
- The owner has delegated repository development within scope. Destructive actions, spending and disclosure of private data require separate authorization.

## Next work, when requested

1. Use the operating principles in actual collaboration. Record significant verified corrections in a privacy-preserving form; avoid recording routine conversation or generating artifacts merely to demonstrate activity.
2. Validate scoring on synthetic known-answer cases for unsupported action claims, mismatched experimental controls, inapplicable corrections and other concrete failure mechanisms.
3. Compare existing approaches and equally informative simple baselines. Freeze held-out tasks, model settings, scoring, budgets, effect size and stopping rules before confirmatory runs.
4. Only if the simple approach fails materially, consider changes to the existing runtime. Its current evaluation harness is exploratory and does not isolate the effect of corrective memory.
5. Report success, failures and cost together. If the stronger baseline matches the proposed method, simplify rather than defending the architecture.

## Evidence boundary

No demonstrated behavioral advantage, independent replication, novelty claim, or completed SAGE-EXP-001 benchmark. The historical runtime test results are recorded, not independently rerun in this review. The current repository is a durable handoff, not an autonomous agent or an instruction synchronization service.

The previous state is retained in Git history. This update reconciles the earlier synthesis plan with the implemented exploratory runtime and the live collaboration baseline; it does not change code or assert improved performance.
