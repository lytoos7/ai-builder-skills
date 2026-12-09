# Changelog

All notable changes to this package are documented here.

## [1.3.4] - 2026-12-09

### Fixed
- `validate_skills.py`: the `compatibility` frontmatter value is now validated, not just allowlisted — it must be a string of at most 500 chars per the Agent Skills spec, so a null, non-string, or over-length value is rejected with a clear error.
- Regression suite: the test asserting an unquoted numeric `name` is typed as a number is now skipped when PyYAML is not installed (the stdlib fallback parser reads scalars as strings), and the module docstring states this honestly; the fallback parser keeps its own dedicated tests.
- CHANGELOG: the 1.3.3 note about PowerShell `Copy-Item -Force` no longer claims stale files are removed — `-Force` overwrites without prompts but does not delete files dropped from a newer release.
- AGENTS.md: the Validation Command section now also lists the regression test command (`python3 -m unittest discover -s tests -v`).
- Regression tests added for the `compatibility` value checks (valid, exactly 500 chars, null, over-length, and non-string).

## [1.3.3] - 2026-12-09

### Fixed
- CI now runs the regression test suite (`python3 -m unittest discover -s tests -v`) in addition to the skills validator, so the round-2 fixes stay verified on every push and pull request. CI installs PyYAML (the validator's primary frontmatter parser) so the suite exercises the same code path as a local run; the no-PyYAML fallback parser keeps its own dedicated tests.
- `validate_skills.py`: the official optional `compatibility` frontmatter key from the Agent Skills spec is now in the allowlist instead of being rejected as an unknown key.
- `estimate_vram.py` and `estimate_llm_cost.py`: non-finite CLI values (`nan`, `inf`) are rejected with a clear error instead of flowing through the range checks and printing `nan`/`inf` totals.
- `validate_jsonl_dataset.py`: an empty (0-row) dataset file is now an error instead of passing with exit 0, and non-UTF-8 input is reported as a clean read error instead of an uncaught `UnicodeDecodeError` traceback.
- README: the PowerShell install commands use `Copy-Item -Recurse -Force`, so reinstalling or upgrading over an existing copy overwrites files without prompts. Note that `-Force` does not delete files that no longer exist in the newer release; remove those manually if a clean copy is required.
- Regression tests added for the `compatibility` allowlist entry, the estimators' finite-input rejection, and the JSONL validator's empty/non-UTF-8 handling.

## [1.3.2] - 2026-12-08

### Fixed
- License scope aligned across `LICENSE`, `README.md`, and `CONTRIBUTING.md`: one license covers one buyer (an individual or a single company) using the package on that buyer's own projects, personal or commercial — including a global install — and redistribution or resale remains prohibited. The "contact Lytoos" lines now name a real channel (the seller page where the product was purchased, or GitHub: https://github.com/lytoos7).
- `publish_to_github.sh`: the `public` visibility option is removed and rejected with a clear error; only private backups are allowed, and repository creation is hard-coded to `--private`.
- Install instructions fixed for fresh directories: `mkdir -p` precedes the copy commands, the single-skill copy lands in `~/.claude/skills/<skill-name>/`, and PowerShell equivalents are documented for Windows.
- The four script-based `SKILL.md` files now give script paths relative to the skill's own folder (consistent with their `references/` and `examples/` paths), with the package-root form noted for running from the unzipped package.
- `validate_skills.py`: a non-string or null `name`/`description` now reports a single root error without cascading length/format/folder errors, and the fallback parser (no PyYAML) treats `null`/`~`/empty values as null like PyYAML, so a null `license` is rejected on that path too.
- `score_evals.py`: a `passed` value must be a real boolean — strings such as `"false"` or `"0"` are rejected instead of being counted as passes — and `_number()` rejects booleans, NaN, and Infinity.
- Regression tests added under `tests/` covering the validator and scoring cases above and the private-only backup script.

## [1.3.1] - 2026-12-07

### Fixed
- Licensing corrected to the Lytoos commercial license across `LICENSE`, this package's `SKILL.md` files, and the README; the package is now documented and delivered as a paid product, and the backup script defaults to a private repository.
- Install instructions rewritten for buyers: install from the unzipped purchased package (copy route or local `npx skills add ./`), with the Python and Node.js requirements stated.
- `validate_jsonl_dataset.py`: rows and messages that are not JSON objects are now reported as clean per-line errors instead of crashing; the secret detector catches modern hyphenated keys (`sk-proj-...`, `sk-ant-api03-...`); email warnings are no longer suppressed by a secret warning in the same message; `--max-chars` must be positive and a directory argument is a clean error.
- `score_evals.py`: non-object rows, malformed lines (with the real line number), and non-numeric `score`/`latency_ms` values are clean errors; a `null` category is grouped as `uncategorized`; an empty `--baseline` file is an explicit error instead of being silently ignored.
- `validate_skills.py`: non-string or empty `name`/`description`/`license` frontmatter values (including a YAML `null` license) are now reported as errors, and a `--help` timeout is reported per script instead of aborting the whole run.
- `estimate_vram.py`: `--kv-gb-per-1k-per-10b` must be positive.
- Agent-loop reference pattern now appends the assistant `tool_calls` message and carries `tool_call_id` on tool results; the `INVALID_STATUS` error example is now consistently `retryable: false`; `recall_at_k` deduplicates retrieved IDs so scores cannot exceed 1.0.
- Sample JSONL files are included for both JSONL tools, and helper commands in the four script-based `SKILL.md` files state that their paths are relative to the package root.

## [1.3.0] - 2026-12-02

First commercial release.

### Added
- References for the four script-based skills, so those four skills now ship both a runnable helper and a deep reference (the other six skills ship a `SKILL.md` plus a deep reference, without a helper script): `eval-design-guide.md` (benchmark sourcing, sizing, metric selection, CI gating), `dataset-quality-guide.md` (cleaning pipeline, near-dedup, split hygiene, DPO pairs), `serving-decision-guide.md` (engine and quantization selection, VRAM budget, throughput knobs), and `cost-optimization-playbook.md` (optimization ladder, caching rules, routing design, latency budget). Each `SKILL.md` links its reference, and the README skills table lists them.

### Changed
- README install commands and publisher credit updated for the Lytoos commercial package, so the documented install steps match how the package is delivered to buyers.

## [1.2.0] - 2026-12-02

Final combined release: all changes in this release were prepared for Lytoos — whose copyright covers the whole package (see LICENSE) — merged, and re-verified end to end.

### Added
- `score_evals.py` gained a `--baseline` option that prints pass-rate, mean-score, and latency deltas against a baseline results file.
- `validate_jsonl_dataset.py` gained warnings for possible API keys/secrets and email addresses in message content, plus a `--max-chars` length-outlier warning.
- Runnable code in references: Reciprocal Rank Fusion and Recall@k/MRR implementations (RAG) and a production FastMCP server boilerplate (MCP); the bounded agent loop with a confirmation gate was added to the agent tool designer reference.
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
- Skill validator (`scripts/validate_skills.py`), GitHub Actions validation workflow, and a one-command private-backup script.
