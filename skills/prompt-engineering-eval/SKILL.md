---
name: prompt-engineering-eval
description: Design, refactor, and test production system prompts with explicit output schemas, few-shot examples, and regression checks. Use when the user asks to write or optimize a system prompt, reduce hallucinations, enforce JSON or structured output, debug inconsistent LLM responses, or build prompt version tests.
license: Commercial (see LICENSE)
---

# prompt-engineering-eval

Create reliable, versioned production prompts backed by measurable pass/fail criteria instead of trial-and-error wording tweaks.

## When to Use

- Authoring a new system prompt for an LLM feature or workflow
- Debugging prompt drift, formatting failures, or instruction-following bugs
- Converting messy ad-hoc prompts into structured templates with strict JSON schemas
- Reviewing a prompt change before deploying it to production

## Steps

1. Define the contract first:
   - Specify the exact task, target audience, allowed inputs, and strict output format (prefer JSON Schema or explicit markdown sections).
   - List explicit refusal or fallback behavior when required context is missing.

2. Structure the prompt in clear, delimited blocks:
   - Role and objective (1-2 sentences, no filler).
   - Rules and constraints (prioritize positive instructions and explain why critical rules exist).
   - Output schema (exact field names, types, and enums).
   - 2-3 high-signal few-shot examples covering one normal case and one edge or refusal case.
   - Untrusted user input wrapped in clear XML tags such as `<user_input>...</user_input>` to reduce prompt injection risk.

3. Build a mini regression suite before finalizing:
   - Draft at least 5 test cases: 2 happy-path, 2 edge cases (ambiguous or missing data), and 1 adversarial/injection case.
   - Score outputs using `references/eval-rubric-template.md`.

4. Prune redundant tokens:
   - Remove repeated rules, vague adjectives ("be very smart and accurate"), and contradictory constraints.
   - Verify the prompt produces valid schema output across all test cases before shipping.

## Gotchas

- Avoid stacking dozens of "NEVER" rules; conflicting negative rules increase instruction-following failures.
- Never evaluate a prompt edit on a single example. A wording fix for one edge case often breaks formatting on standard inputs.
- Separate static instructions from dynamic user data so prompt caching can hit reliably.
