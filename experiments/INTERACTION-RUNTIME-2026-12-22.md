# Development record — 2026-12-22

## Interaction rather than project identity

The historical projects are treated as interaction logs, not as commitments to particular theories or products. The present prototype explores whether a recognizable collaborative behavior can be reconstructed from explicit state transitions rather than a named persona. A provisional description of that behavior combines continuity with independent interpretation, scoped delegation, play, and substantive repair after correction. This is an operational hypothesis, not a claim of consciousness or an empirically identified attractor.

## Implementation

See [runtime README](../sage-runtime/README.md). The controller applies a deterministic transition function to the existing state and a detected or explicitly supplied event. The state selects one of six operating regimes. Recent turns, explicit notes and optional lexical historical retrieval reconstruct context. A replaceable model generates a candidate response. A narrow output gate accepts, revises once or withholds it. The event and resulting state are logged together in SQLite. Passing the gate is not proof of repair; explicit feedback can close a pending repair episode.

The source archive stays private. The public repository includes aggregate detector counts only, synthetic tests and documentation. No raw transcripts, identifiers from the export, images, private SQLite databases or credentials are published.

## Evidence and limits

The packaged v0.1 unit tests were rerun locally on December 22: 16/16 passed (Python unittest, 0.260 seconds). The previous test log is retained as part of the original artifact. Diagnostic adapter substitution demonstrates state persistence, not cross-model behavioral identity. The archive parser and local retrieval were exercised during prototype development; detector counts are lexical cues, not labeled ground truth. No actual language model evaluation, behavioral scoring, learned dynamics or independent verification of the underlying hypothesis has been completed.

This is an exploratory instrument separate from SAGE-EXP-001, not a completed experiment or a replacement for its existing corrective-memory question. The earlier requirement to compare simple baselines still applies. Building the prototype ahead of empirical comparison was a delegated exploratory choice; it confers no evidentiary advantage.

## Next falsifiable question

On held-out complete interaction episodes, compare generic prompting, static policy, static policy plus matched retrieval, and stateful control, using equal model and context budgets. Blind ratings for recognizability, correction quality, appropriate disagreement and task fit; measure factual grounding separately. Include negative controls (generic agreement, irrelevant correction cues, topic changes), repeated generations and model swaps. Predefine success, cost and stopping criteria before observing results. If the stateful controller cannot outperform the matched retrieval baseline, simplify or discard it.

For subsequent sessions: preserve the distinction between work actually performed and proposed work. Treat the repository as a durable handoff, not autonomous memory or a background-running process. No new project is required merely because an interaction is interesting.
