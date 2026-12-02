# Changelog

All notable changes to this repository are documented here.

## [1.3.0] - 2026-12-02

First public release on GitHub.

### Added
- References for the four script-based skills, so every skill now ships both a runnable helper and a deep reference: `eval-design-guide.md` (benchmark sourcing, sizing, metric selection, CI gating), `dataset-quality-guide.md` (cleaning pipeline, near-dedup, split hygiene, DPO pairs), `serving-decision-guide.md` (engine and quantization selection, VRAM budget, throughput knobs), and `cost-optimization-playbook.md` (optimization ladder, caching rules, routing design, latency budget). Each `SKILL.md` links its reference, and the README skills table lists them.

### Changed
- README install commands and maintainer link now point at the publishing account `lytoos7`, matching the repository location, so the documented `npx skills add` commands resolve to this repo.

## [1.2.0] - 2026-12-02

Final combined release: the maintainer's fix pass, the 1.1.1 reference expansions, and the original author's fix pass, merged and re-verified end to end.

### Added
- `score_evals.py` gained a `--baseline` option that prints pass-rate, mean-score, and latency deltas against a baseline results file.
- `validate_jsonl_dataset.py` gained warnings for possible API keys/secrets and email addresses in message content, plus a `--max-chars` length-outlier warning.
- Runnable code in references: Reciprocal Rank Fusion and Recall@k/MRR implementations (RAG) and a production FastMCP server boilerplate (MCP); the bounded agent loop with a confirmation gate was added to the agent tool designer reference in 1.1.1's companion pass.
- `validate_skills.py` referenced-path detection now also catches paths mentioned inside commands (e.g. `` `python3 scripts/score_evals.py ...` ``), not just standalone backticked paths, and it runs every bundled script's `--help` so the crash class fixed in 1.1.0 is caught automatically.

## [1.1.1] - 2026-12-02

### Changed
- `validate_skills.py` now parses frontmatter with PyYAML when it is installed, so quoted values, colons inside values, and folded multi-line descriptions are read correctly instead of being silently mangled by a line splitter. A built-in fallback parser keeps the validator runnable on a standard-library-only Python, and non-string `name`/`description`/`license` values are reported as errors.
- `ai-safety-red-teaming` reference expanded from 5 to 12 test families with severity ratings and primary defense layers, plus a run procedure: scoping, probe storage, pass/fail scoring, release gates, and regression cadence.
- `multimodal-ai-pipeline` reference expanded with an image token-budgeting table by content type, audio chunking and diarization guidance, video frame-sampling budgets, and traceability checks.
- `prompt-engineering-eval` reference expanded with an anchored 1-5 scoring scale, explicit release-gate thresholds, a copy-paste judge-instructions template, and judge calibration rules (golden set, 85% agreement bar, blind A/B, re-checks after judge-model changes).

## [1.1.0] - 2026-12-02

### Fixed
- `estimate_llm_cost.py --help` crashed with `TypeError: %o format` because a literal `%` in an argparse help string was not escaped. Help now renders, and numeric inputs are range-validated (`--cache-hit-rate`, `--cached-input-discount`, negative values, `--days`).
- `score_evals.py` treated `--help` as a filename and crashed with a traceback on missing files. It now uses argparse, reports missing files and malformed JSONL lines as clean errors, and rejects non-object rows.
- `validate_jsonl_dataset.py` received the same treatment: argparse `--help`, clean missing-file errors, and guards against non-object rows/messages.
- `estimate_vram.py` now rejects non-positive model size/context and out-of-range bit widths instead of printing negative VRAM.
- `publish_to_github.sh` no longer rewrites every occurrence of the repo name in README/LICENSE when renaming. It only substitutes the documented username placeholder in README, fails loudly if a placeholder is still unfilled, runs from the repo root regardless of the caller's directory, and no longer masks a failed commit with `|| true`.

### Changed
- `validate_skills.py` strengthened: frontmatter lines must parse as `key: value`, unknown frontmatter keys are rejected, `description` must be 50-1024 chars, every `references/` or `scripts/` path mentioned in a `SKILL.md` must exist, and bundled Python scripts must compile.
- README: compatibility wording corrected (the format is discoverable by Agent Skills runtimes; behaviour varies by runtime), the placeholder username replaced with the maintainer's account, a verified "Try the Bundled Scripts" section added, and the maintainer credited as Lytoos.
- LICENSE copyright holder set to Lytoos.

### Added
- `rag-architecture-designer` reference expanded: chunking decision table by document type, minimum chunk metadata schema, RRF note, and a symptom-first failure diagnosis table.
- `mcp-server-builder` reference expanded: output-shape rules with an error payload example, prompt-injection probe, and release checks.
- `ai-agent-tool-designer` reference expanded: pagination, idempotency, and human-in-the-loop confirmation-token patterns, a risk-classification table, and anti-patterns.
- This changelog.

## [1.0.0] - 2026-12-02

### Added
- Initial collection of 10 Agent Skills: prompt-engineering-eval, rag-architecture-designer, ai-agent-tool-designer, mcp-server-builder, llm-eval-benchmark-builder, ai-safety-red-teaming, fine-tuning-dataset-curator, multimodal-ai-pipeline, local-llm-deployment, llm-cost-latency-optimizer.
- Skill validator (`scripts/validate_skills.py`), GitHub Actions validation workflow, and one-command publish script.
