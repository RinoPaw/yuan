# Yuan research guide

For a factual lookup, cite the primary record. Stop there if it answers the question. Reuse current guidance and evidence. Refresh changed sources and verify live state before consequential decisions.

## Research

- Before planning, implementing, running or interpreting an experiment, read [R0](foundations/R0_CHARTER.md). R0 governs research and evaluation. Simulations follow the declared substrate laws. Use [RESEARCH_MAP.md](RESEARCH_MAP.md) for programme status. Check the relevant stage and its primary records. Consult history only as needed. [Archive index](docs/research/ARCHIVE_INDEX_20261209.md).
- For literature search, cross-field ideation, hypothesis design or evidence audit, use [yuan-research](.agents/skills/yuan-research/SKILL.md) and its evidence ledger. Follow only the relevant route. The skill grants no authority to change the model or validate a claim.
- This repository is the unified workspace and sole record authority for all agents; see [WORKSPACE.md](WORKSPACE.md) for roles, task claiming, branches and handoff. Chat is not a record: conclusions and task state must land here.
- Keep protocol minimal (owner correction 2026-12-16): before a run, write down seeds, parameters and acceptance criteria; keep failures, never swap seeds or move thresholds after seeing results; development work never uses the 32 formal seeds; code version, config and results must be reproducible. Drop sign-off, receipt, sealing or layered qualification rituals that cannot name a concrete error they prevent. Downgrade unclear old evidence to reference or rerun cleanly instead of adding process to rescue it.
- Explain major model changes and record proposed charter amendments separately. Obtain owner approval before either change. Keep all 32 formal validation seeds frozen. Their use requires P6 admission and explicit approval of the frozen confirmation protocol.
- Preserve the original protocol, code revision, parameters, seeds, raw results, audits, failures and negative findings. Separate development, calibration, reproduction and independent confirmation.
- Deterministically reconstructible intermediate files, duplicate extractions and replay outputs, temporary build artifacts and caches may be deleted directly after verifying the required primary evidence and reproducibility inputs are retained. Archive each durable evidence item once; record cleanup scope and retained hashes. Do not delete unique evidence or failed-run records under this rule, or rewrite Git history.
- Prefer local computation. Within the approved design, parallelize independent experiments and resolve routine implementation errors. Record how findings affect the unified programme and update the map when warranted.

## Operations

Write once at the authoritative source. Preserve raw evidence and provenance. Never publish secrets. Respect explicit denials and do not route blocked actions through another agent.

Consult the relevant section of [operations](docs/AGENT_OPERATIONS.md) when needed.

- Run `discover` on first Reinor use per session. Use UTF-8 Base64 for shell commands.
- Read the authoritative source before editing it. Consult the ownership table for uncertain cases or synchronization. For catalog edits, lock Tencent’s live manifest as described in operations.
- When an approved experiment cannot run here, prepare and commit the reproducible handoff package before transfer.
