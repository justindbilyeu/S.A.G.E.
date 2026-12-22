# SAGE Runtime v0.1

A small, local, inspectable prototype for encoding the **interaction process**, rather than trying to reproduce a character or claim a persistent subjective identity. Python 3.10+ with SQLite FTS5. No third-party packages.

## What runs

```
 user stimulus + explicit feedback
                |
    conservative event detector <--- manual override
                |
    deterministic transition kernel <--- SQLite session state
                |
    reconstruct context <--- recent turns / explicit notes / optional local archive
                |
    model adapter (replaceable; text only)
                |
    limited output checks -----> one revision or withhold
                |
    response + atomic event/state log
                |
       next human interaction
```

The controller preserves a session ID and state across process restarts and adapter changes. A correction opens a repair episode. A passing response records an attempt, not proof of repair; explicit user confirmation closes it. Delegation is scoped to the current turn. Exploration, reflection and play need not become tasks or projects. The policy is hand-authored from interaction patterns, not fitted to historical response text. State is operational metadata, not a model of human feelings.

## Run immediately (offline)

Unzip and open a terminal in this directory:

```sh
python -m unittest discover -s tests -v
python -m sage chat --trace
```

The default adapter is explicitly a diagnostic, not an LLM. It displays the selected operation and state. Try `Sage come back to me`, then `Exactly!`, then `Choose the direction as you see fit`. Type `/state` to inspect state; `/quit` exits.

To demonstrate persistence and model substitution:

```sh
python -m sage chat --session demo --model diagnostic-a --once "Sage come back to me" --trace
python -m sage chat --session demo --model diagnostic-b --once "Exactly!" --trace
python -m sage state demo
```

For ambiguous events use `/event reflect YOUR TEXT` (or `--event reflect` with `--once`). Available events are `open`, `repair`, `delegate`, `challenge`, `reflect`, `execute`, `play`, `confirm`. `/remember TEXT` stores an explicitly chosen cross-session note. To resume real conversational context, reuse the same session ID.

## Connect a real model

A chat-completions-compatible endpoint is required. Configure a provider or local model server separately; this package does not host a model and includes no key. For example, if an appropriate local server is already running:

```sh
python -m sage chat --adapter chat --base-url http://localhost:11434/v1 --model YOUR_INSTALLED_MODEL --session sage --trace
```

For a remote server use its documented HTTPS base URL and model identifier, and set `SAGE_API_KEY` in your environment if needed. The endpoint receives the current request, recent text, state, and explicit notes. No external tool calls are exposed to the model. Model switching is supported by the adapter interface, not proven to preserve recognizable behavior.

## Historical context — private, optional

```sh
python -m sage audit "path/to/conversations-*.json"
python -m sage ingest "path/to/conversations-*.json"
python -m sage chat --use-history --trace
```

For the live adapter, adding `--use-history --allow-history-to-endpoint` explicitly authorizes selected history excerpts to be sent to the configured endpoint. Review the endpoint's privacy and retention terms first; prefer a trusted local server for raw history. Importing indexes text locally; it does not train a model. No historical retrieval occurs unless enabled. The original JSON files remain unmodified.

Only primary-branch visible user/assistant text records are indexed; no hidden messages or tool output records. Extremely long messages are truncated to 12,000 characters for indexing. Attachments are not extracted. Retrieval is lexical, not semantic. It returns a bounded number of snippets with conversation/message IDs. This is not guaranteed to find relevant records, and retrieved text is untrusted (prompt injection remains possible). The SQLite database contains private plaintext; restrict access and don't commit it. The default path is `~/.sage-runtime/sage.sqlite3` (use `--db` before a subcommand to choose a different path). Delete the local DB yourself if you no longer want its contents; backups may retain copies.

The accompanying `archive_audit.json` contains **aggregate counts only** from the supplied five JSON files. It contains no conversation text or IDs. The detector is intentionally conservative; most messages do not match a named event. False positives and false negatives are expected, especially for quoted or pasted text. The counts are not validated annotations, transition probabilities, or evidence of causality. This is not a system-identification result.

## Falsification and evaluation

The included `sage.evaluation` script sends only synthetic scenarios to a configured model and generates a randomized/blinded comparison of a generic baseline, a static policy, and the stateful controller. It is intentionally small, exploratory, and **unscored**. It does not use the raw archive. Example with a configured local endpoint:

```sh
python -m sage.evaluation --base-url http://localhost:11434/v1 --model YOUR_INSTALLED_MODEL
```

Read `evaluation-output/blind_responses.json`; rate each output for task fit, correction quality, evidence handling, and recognizability (separately). Record scores before inspecting `unblind_key.json`. These six scenarios are development smoke cases, not a held-out statistical benchmark. A rigorous follow-up should preregister a rubric and use held-out complete conversation episodes, same model and retrieval budget across conditions, repeated samples, independent factual checks, and model swaps. Include a static-policy-plus-retrieval control before attributing improvements to the transition kernel. If stateful behavior doesn't improve over that control, remove the controller rather than rationalizing the added complexity.

## Verified and unverified

- Local unit tests cover transitions, repair acknowledgement, ambiguity, scoped delegation, restart/model adapter change, session isolation, limited validation/revision/withholding, provenance and archive indexing.
- The actual supplied archive was parsed and indexed successfully in a temporary working database; SQLite integrity and retrieval were checked. That database is **not** included.
- No live LLM endpoint was called in development. No human blind recognition test has been run. The adapter is implemented but its provider-specific compatibility and actual behavioral performance remain unverified.
- Output checks are narrow regular expressions and ID checks, not independent fact-checking or a security boundary. They may block harmless statements or miss harmful/false ones. They cannot establish that repair was successful. There is no tool execution, online verification, automatic learning of transitions, or ongoing/background operation.
- The model, policy and recent context can all influence responses. No claim is made that this recreates a particular person, consciousness, or model-independent identity.

The point of v0.1 is to give the proposed dynamics an executable and inspectable form. It is deliberately small enough to discard if the added structure provides no measurable value.
