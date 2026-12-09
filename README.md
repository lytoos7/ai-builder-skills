# AI Builder Skills

A collection of 10 open-standard [Agent Skills](https://agentskills.io/specification) for engineers, researchers, and product builders creating AI applications, RAG pipelines, MCP servers, autonomous agents, multimodal apps, and fine-tuned or self-hosted models.

Every skill is a plain `SKILL.md` file (plus small `references/` checklists and standard-library-only Python helpers in `scripts/`), so it can be used by any agent runtime that supports the Agent Skills format — including Gemini CLI, Claude Code, Muse, Cursor, GitHub Copilot, and OpenAI Codex. Compatibility means the format is discoverable by those tools; behaviour may vary by runtime version, so run the validator below after installing.

Published by Lytoos as a paid package. This is the commercial edition: it is delivered as a download to buyers and is not a free public repository (see [LICENSE](LICENSE)).

## Install (from your purchased package)

You need:

- **Python 3.10 or newer** — for the validator and the bundled helper scripts. On Windows, run it as `python` or `py -3` if `python3` opens the Microsoft Store instead of Python.
- **Node.js 22.20 or newer — only for the optional `npx skills` route** in step 3. The copy route in step 2 does not need Node.js.

1. Download the package from your purchase and unzip it. Open a terminal in the unzipped `ai-builder-skills` folder.

2. Copy the skills into your agent (simplest route, works everywhere):

```bash
# All 10 skills, into the current project (Claude Code layout shown)
mkdir -p .claude/skills
cp -r skills/* .claude/skills/

# Or a single skill, globally (the target directory is created first,
# so the skill lands in ~/.claude/skills/mcp-server-builder/)
mkdir -p ~/.claude/skills
cp -r skills/mcp-server-builder ~/.claude/skills/
```

   On Windows (PowerShell), the equivalent is:

```powershell
# All 10 skills, into the current project
New-Item -ItemType Directory -Force -Path .claude\skills | Out-Null
Copy-Item -Recurse -Force skills\* .claude\skills\

# Or a single skill, globally
New-Item -ItemType Directory -Force -Path $HOME\.claude\skills | Out-Null
Copy-Item -Recurse -Force skills\mcp-server-builder $HOME\.claude\skills\
```

   Other runtimes use their own skills directory (for example `.agents/skills/` for Gemini CLI); copy the same folders there.

3. Optional: if your runtime supports the `skills` CLI, install from the local folder instead of a remote repository:

```bash
npx skills add ./ --list
npx skills add ./ --skill mcp-server-builder
```

4. Verify the installation:

```bash
python3 scripts/validate_skills.py
```

   The validator must report all 10 skills as OK.

### Platform-Specific Setup

- **Gemini CLI**: Copy any folder from `skills/` into `.agents/skills/`, or use the local `npx skills add ./` route above.
- **Claude Code**: Copy any folder from `skills/` into `.claude/skills/` (project) or `~/.claude/skills/` (global).
- **Muse**: Copy any folder from `skills/` into your Muse skills directory, or import the unzipped folder using standard `SKILL.md` discovery.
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

Sample data is included so the two JSONL tools can be tried immediately:

```bash
python3 skills/fine-tuning-dataset-curator/scripts/validate_jsonl_dataset.py skills/fine-tuning-dataset-curator/examples/sample-dataset.jsonl
python3 skills/llm-eval-benchmark-builder/scripts/score_evals.py skills/llm-eval-benchmark-builder/examples/sample-results.jsonl --baseline skills/llm-eval-benchmark-builder/examples/sample-baseline.jsonl
```

Every script supports `--help`.

## Validate Before You Commit

```bash
python3 scripts/validate_skills.py
```

The validator checks frontmatter, folder/name consistency, description length, that every `references/` and `scripts/` file mentioned in a `SKILL.md` actually exists, and that bundled Python scripts compile. Run it after installing and after any edit you make to your copy.

## Keeping a Private Backup Copy

One license covers one buyer (an individual or a single company) using this package on that buyer's own projects, personal or commercial — including a global install into `~/.claude/skills/` for the buyer's own projects. It does not allow publishing this package, or a fork of it, to a public repository or marketplace, and redistribution or resale is not allowed (see [LICENSE](LICENSE)). If you keep a version-controlled backup, keep it **private**:

```bash
bash scripts/publish_to_github.sh <your-github-username> ai-builder-skills
```

The script validates the skills, commits your copy, and creates a **private** repository by default. If the folder already has an `origin` remote, it pushes to that remote instead of trying to create a new repository.

## Changelog

See [CHANGELOG.md](CHANGELOG.md).

## License

Commercial license. See [LICENSE](LICENSE). This package may not be redistributed, resold, or published to a public repository. Questions: contact Lytoos through the seller page where you purchased this product, or via GitHub: https://github.com/lytoos7
