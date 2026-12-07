---
name: ai-agent-tool-designer
description: Design reliable AI agent workflows, tool/function JSON schemas, guardrails, human-in-the-loop approvals, and error recovery patterns. Use when the user asks to build an AI agent, design MCP tools or function calling schemas, fix agent loops, add safety approvals for destructive actions, or decide between a workflow and an autonomous agent.
license: Commercial (see LICENSE)
---

# ai-agent-tool-designer

Build predictable, debuggable AI agents by starting with the simplest control flow and designing crisp, self-describing tools.

## When to Use

- Deciding whether a task needs a deterministic workflow or an autonomous agent loop
- Designing function-calling or MCP tool definitions and parameter schemas
- Adding human-in-the-loop (HITL) confirmation gates for mutating or high-risk actions
- Fixing infinite tool-call loops, hallucinated parameters, or brittle multi-agent handoffs

## Steps

1. Pick the simplest architecture that fits:
   - Use a deterministic workflow (chaining, routing, parallel fan-out) when the steps are known in advance.
   - Use an autonomous agent loop only when the number of steps or tool sequence depends dynamically on intermediate results.

2. Design high-leverage, unambiguous tools:
   - Keep each tool focused on one clear outcome; merge chatty low-level endpoints into task-oriented tools when appropriate.
   - Write concrete parameter descriptions with formats, units, and enums (see `references/tool-schema-patterns.md`).
   - Return structured, actionable error messages telling the model what failed and how to recover (e.g. valid enum options or retry guidance).

3. Add hard safety boundaries and budgets:
   - Classify every tool as `read-only`, `reversible-write`, or `irreversible-action`.
   - Require explicit human confirmation before executing irreversible actions (sending emails, payments, deleting records).
   - Set hard caps on max loop iterations, tool timeout seconds, and token spend per run.

4. Instrument full trace observability:
   - Log every prompt, tool call, arguments, tool output, latency, and stop reason with a shared `trace_id`.

## Gotchas

- Giving an agent 30+ overlapping tools degrades tool-selection accuracy. Keep active tool sets lean or load tools dynamically.
- Never return raw HTML or multi-megabyte JSON dumps directly into the agent context; paginate, summarize, or filter tool outputs.
- Always test tool failure paths (timeouts, 429 rate limits, empty results) so the agent degrades gracefully instead of looping.
