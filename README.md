# AI Builder Skills

A collection of 10 open-standard [Agent Skills](https://agentskills.io/specification) for engineers, researchers, and product builders creating AI applications, RAG pipelines, MCP servers, autonomous agents, multimodal apps, and fine-tuned or self-hosted models.

Every skill is a plain `SKILL.md` file (plus small `references/` checklists and standard-library-only Python helpers in `scripts/`), so it can be used by any agent runtime that supports the Agent Skills format — including Gemini CLI, Claude Code, Muse, Cursor, GitHub Copilot, and OpenAI Codex. Compatibility means the format is discoverable by those tools; behaviour may vary by runtime version, so run the validator below after installing.

Maintained by [Lytoos](https://github.com/lytoos7).

## Quick Install

### Universal CLI (`npx skills` or `gh skill`)

```bash
# List all skills in this repo
npx skills add lytoos7/ai-builder-skills --list

# Install all 10 skills into your current project
npx skills add lytoos7/ai-builder-skills

# Install a single skill
npx skills add lytoos7/ai-builder-skills --skill mcp-server-builder

# Or install via GitHub CLI (v2.90+)
gh skill install lytoos7/ai-builder-skills
```

### Platform-Specific Setup

- **Gemini CLI**: Install via `npx skills add lytoos7/ai-builder-skills`, or copy any folder from `skills/` into `.agents/skills/`.
- **Claude Code**: Copy any folder from `skills/` into `.claude/skills/` (project) or `~/.claude/skills/` (global), or install via `npx skills add`.
- **Muse**: Copy any folder from `skills/` into your Muse skills directory, or import the repository directly using standard `SKILL.md` discovery.
- **Other runtimes (Cursor, Copilot, Codex)**: Point the tool at the `skills/` directory, or copy the individual skill folders into the skills directory your runtime documents.

## Included Skills (10)

| Skill | What It Helps You Build | Bundled Resources |
| :--- | :--- | :--- |
| [`prompt-engineering-eval`](skills/prompt-engineering-eval/SKILL.md) | Production system prompts, JSON schemas, and regression checks | `references/eval-rubric-template.md` |
| [`rag-architecture-designer`](skills/rag-architecture-designer/SKILL.md) | Chunking, hybrid search (BM25 + dense), reranking, and citation grounding | `references/chunking-and-retrieval-checklist.md` |
| [`ai-agent-tool-designer`](skills/ai-agent-tool-designer/SKILL.md) | Agent control loops, tool schemas, HITL approvals, and error recovery | `references/tool-schema-patterns.md` |
| [`mcp-server-builder`](skills/mcp-server-builder/SKILL.md) | Model Context Protocol (MCP) servers, tools, resources, and security | `references/mcp-design-checklist.md` |
| [`llm-eval-benchmark-builder`](skills/llm-eval-benchmark-builder/SKILL.md) | Golden datasets, LLM-as-a-judge rubrics, and automated scoring | `scripts/score_evals.py`, `references/eval-design-guide.md` |
| [`ai-safety-red-teaming`](skills/ai-safety-red-teaming/SKILL.md) | Prompt-injection, jailbreak, PII leakage, and output-guardrail audits | `references/red-team-test-matrix.md` |
| [`fine-tuning-dataset-curator`](skills/fine-tuning-dataset-curator/SKILL.md) | Clean, deduplicated JSONL datasets for SFT, LoRA, QLoRA, and DPO | `scripts/validate_jsonl_dataset.py`, `references/dataset-quality-guide.md` |
| [`multimodal-ai-pipeline`](skills/multimodal-ai-pipeline/SKILL.md) | Image, audio, video, and PDF-vision extraction and token budgeting | `references/multimodal-preprocessing-guide.md` |
| [`local-llm-deployment`](skills/local-llm-deployment/SKILL.md) | Open-weight quantization, VRAM sizing, and Ollama/vLLM serving | `scripts/estimate_vram.py`, `references/serving-decision-guide.md` |
| [`llm-cost-latency-optimizer`](skills/llm-cost-latency-optimizer/SKILL.md) | Token cost modeling, prompt caching, batching, and model routing | `scripts/estimate_llm_cost.py`, `references/cost-optimization-playbook.md` |

## Try the Bundled Scripts

All helpers use only the Python standard library (Python 3.10+). Verified output:

```bash
$ python3 skills/local-llm-deployment/scripts/estimate_vram.py --params-b 8 --bits 4.5
Model weights (8.0B @ 4.5-bit) : 4.19 GB
KV cache (8.0k x 1 seq)     : 0.32 GB
Runtime/activation overhead       : 1.00 GB
Estimated total VRAM required     : 5.51 GB

$ python3 skills/llm-cost-latency-optimizer/scripts/estimate_llm_cost.py \
    --requests-per-day 1000 --avg-input-tokens 2000 --avg-output-tokens 500 \
    --input-price-per-1m 3 --output-price-per-1m 15
Monthly requests     : 30,000
Monthly input tokens : 60.00M (cached: 0.00M)
Monthly output tokens: 15.00M
Input cost           : $180.00
Output cost          : $225.00
Total monthly cost   : $405.00
```

Every script supports `--help`.

## Validate Before You Commit

```bash
python3 scripts/validate_skills.py
```

The validator checks frontmatter, folder/name consistency, description length, that every `references/` and `scripts/` file mentioned in a `SKILL.md` actually exists, and that bundled Python scripts compile. The same check runs in GitHub Actions on every push and pull request.

## Publish Your Own Fork to GitHub

Requires `git` and an authenticated [GitHub CLI `gh`](https://cli.github.com/):

```bash
bash scripts/publish_to_github.sh <your-github-username> ai-builder-skills public
```

Or validate and push manually:

```bash
python3 scripts/validate_skills.py
git init -b main
git add .
git commit -m "Initial commit: add 10 AI builder agent skills"
gh repo create ai-builder-skills --public --source=. --remote=origin --push
```

## Changelog

See [CHANGELOG.md](CHANGELOG.md).

## License

MIT License. See [LICENSE](LICENSE).
