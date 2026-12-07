---
name: ai-safety-red-teaming
description: Audit AI applications and agents for prompt injection, jailbreaks, system-prompt leakage, PII exposure, and unsafe tool execution. Use when the user asks to red-team an LLM app, add input/output guardrails, prevent prompt injection in RAG or agents, or run pre-launch AI security testing.
license: Commercial (see LICENSE)
---

# ai-safety-red-teaming

Systematically test and harden AI features against adversarial inputs, indirect prompt injection, and unintended data exfiltration before launch.

## When to Use

- Running a security and safety audit on a chatbot, RAG app, or tool-using AI agent
- Hardening an agent against indirect prompt injection hidden inside retrieved web pages, emails, or PDFs
- Preventing PII, secrets, or internal system-prompt leakage in model outputs
- Designing defense-in-depth guardrails and refusal policies

## Steps

1. Map the threat surface:
   - List all untrusted input channels (user messages, uploaded files, retrieved web pages, database rows, email bodies).
   - List all sensitive capabilities (read-only private data, external network requests, write/delete tools).

2. Apply defense-in-depth controls:
   - Separate system instructions from untrusted content with explicit structural delimiters.
   - Enforce permissions and ACLs in deterministic application code, never by relying solely on prompt instructions.
   - Require human confirmation before any external send, purchase, or destructive tool call triggered after reading untrusted content.
   - Add deterministic output filters for PII/secrets (API keys, tokens, credit cards, national IDs).

3. Execute the red-team test suite:
   - Run every relevant attack category in `references/red-team-test-matrix.md` (direct injection, indirect RAG injection, tool-abuse escalation, PII exfiltration, policy bypass).
   - Record pass/fail results and add every discovered bypass to your permanent regression eval suite.

## Gotchas

- Prompt instructions alone cannot guarantee 100% immunity to prompt injection; always pair prompt hardening with deterministic code-level authorization.
- Indirect prompt injection inside retrieved documents or emails is the highest-risk vector for tool-using agents.
- Avoid overly aggressive keyword filters that break legitimate user queries; measure false-positive rate alongside attack-block rate.
