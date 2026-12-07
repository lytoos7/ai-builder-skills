# Agent Tool Schema Best Practices

## Good Tool Design Example (JSON Schema)

```json
{
  "name": "search_orders",
  "description": "Search customer orders by status or date window. Returns up to 20 matching orders.",
  "parameters": {
    "type": "object",
    "properties": {
      "customer_email": {
        "type": "string",
        "description": "Exact customer email address (e.g. user@example.com)."
      },
      "status": {
        "type": "string",
        "enum": ["pending", "shipped", "delivered", "cancelled"],
        "description": "Optional order status filter."
      },
      "limit": {
        "type": "integer",
        "minimum": 1,
        "maximum": 20,
        "default": 10
      }
    },
    "required": ["customer_email"]
  }
}
```

## Actionable Error Payload Pattern

Errors must tell the model what failed and how to recover — a bare exception
makes the agent guess, retry blindly, or loop.

```json
{
  "status": "error",
  "error_code": "INVALID_STATUS",
  "message": "Status 'completed' is not valid. Use one of: pending, shipped, delivered, cancelled.",
  "retryable": false
}
```

Rules:
- `error_code` is stable and machine-readable; `message` is for the model, not a stack trace.
- `retryable: false` for invalid arguments and permission errors; `true` only for transient failures (timeouts, 429s).
- For enum/format errors, list the valid values in the message.

## Pagination Pattern

Never return an unbounded list into the agent context. Return a page plus a cursor:

```json
{
  "status": "ok",
  "items": ["...at most `limit` items..."],
  "next_cursor": "eyJvZmZzZXQiOjIwfQ",
  "total_matching": 137
}
```

- Default `limit` small (10-20); hard-cap it in the schema (`maximum`).
- `total_matching` lets the agent decide whether paging further is worth the tokens.

## Idempotency Pattern (mutating tools)

Agents retry. A retried `create_payment` must not charge twice.

- Accept an `idempotency_key` parameter and instruct the model to reuse the same key when retrying the same intended action.
- On the server, store the first result per key and return it for duplicate keys instead of re-executing.

```json
{
  "idempotency_key": {
    "type": "string",
    "description": "Unique key for this intended action. Reuse the exact same value when retrying; a new value means a new action."
  }
}
```

## Human-in-the-Loop Confirmation Pattern

For irreversible actions, split the tool into a preview step and an execute step:

1. `prepare_refund` — validates the request and returns a confirmation payload:
   `{ "summary": "Refund $49.00 to user@example.com for order #881", "confirmation_token": "cfm_9f2", "expires_in_seconds": 300 }`
2. The host shows the summary to a human; only on approval does the agent call
   `execute_refund` with the `confirmation_token`.
3. The server rejects expired or mismatched tokens. The model can never mint its own token.

## Risk Classification (apply to every tool before shipping)

| Class | Examples | Required guard |
| :--- | :--- | :--- |
| `read-only` | search, get, list | None beyond input validation |
| `reversible-write` | create draft, update label | Idempotency key; audit log entry |
| `irreversible-action` | send email, charge card, delete record | Human confirmation token + audit log entry |

## Anti-Patterns

- One mega-tool with a `mode` enum that switches between unrelated behaviours — split it.
- Free-text parameters where an enum or bounded integer would do.
- Returning raw HTML, stack traces, or full database rows to the model.
- Tool descriptions that repeat the tool name ("search_orders: searches orders") instead of stating scope, limits, and return shape.

## Bounded Agent Loop with Confirmation Gate (Python pattern)

```python
IRREVERSIBLE_TOOLS = {"send_email", "issue_refund", "delete_record"}


def run_bounded_agent(messages: list[dict], call_llm, execute_tool, confirm_fn, max_steps: int = 8):
    # Each tool call is assumed to expose a stable `id` (plus `name` and
    # `arguments`), as OpenAI-, Anthropic-, and Gemini-style APIs provide.
    for step in range(1, max_steps + 1):
        response = call_llm(messages)
        if not response.tool_calls:
            return response.final_text

        # Append the assistant message that requested the tools BEFORE any
        # tool results. APIs reject a "tool" message that does not follow an
        # assistant message carrying the matching tool_calls.
        messages.append({
            "role": "assistant",
            "content": None,
            "tool_calls": [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {"name": tc.name, "arguments": tc.arguments},
                }
                for tc in response.tool_calls
            ],
        })

        for tc in response.tool_calls:
            if tc.name in IRREVERSIBLE_TOOLS:
                approved = confirm_fn(tc.name, tc.arguments)
                if not approved:
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "name": tc.name,
                        "content": '{"status":"cancelled","reason":"User declined action"}',
                    })
                    continue

            result = execute_tool(tc.name, tc.arguments, timeout_sec=15)
            messages.append({"role": "tool", "tool_call_id": tc.id, "name": tc.name, "content": result})

    return "Stopped: reached maximum tool-call step limit without final answer."
```
