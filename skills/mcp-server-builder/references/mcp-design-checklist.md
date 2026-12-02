# MCP Server Pre-Release Checklist

## Protocol & Transport
- [ ] All diagnostic logs written to `stderr` (never `stdout` in stdio mode)
- [ ] Timeouts and retries configured for upstream HTTP/DB calls
- [ ] Transport chosen deliberately: `stdio` for local single-user tools, Streamable HTTP for shared/remote servers
- [ ] Server starts cleanly with no credentials for read-only discovery (tools list must not require a write token)

## Tool Design
- [ ] Tool names use clear `verb_noun` snake_case (e.g. `search_tickets`, `create_issue`)
- [ ] Every parameter has a type, clear description, and enum/bounds where applicable
- [ ] List endpoints support pagination and cap maximum returned items
- [ ] Tool count is lean (roughly 5-12 cohesive tools); raw 1:1 REST endpoint dumps were merged into task-oriented tools
- [ ] Each tool description states what it returns and its limits, not just what it does
- [ ] Mutating tools are annotated as mutating; read-only tools are annotated read-only where the SDK supports it

## Output Shape
- [ ] List results include a total/next-cursor so the agent knows whether more data exists
- [ ] Large payloads are summarized or paginated — no multi-megabyte blobs returned into the agent context
- [ ] Errors are structured: a stable error code, a human-readable message, and what the agent should change before retrying

Example error payload:

```json
{
  "status": "error",
  "error_code": "ISSUE_NOT_FOUND",
  "message": "Issue #4821 does not exist in project 'core'. Check the project key and try again.",
  "retryable": false
}
```

## Security
- [ ] Secrets loaded from environment variables or secret manager (never hardcoded)
- [ ] Parameterized queries used for all database calls
- [ ] File access restricted to an explicit allowlisted root directory; `../` traversal tested
- [ ] Remote (HTTP) servers authenticate every request (OAuth or bearer token) and run over HTTPS
- [ ] Least-privilege credentials: the server's API token can only do what its tools need
- [ ] Destructive tools (`delete_*`, `drop_*`) require a confirmation parameter or a dry-run mode
- [ ] Tool inputs from the model are treated as untrusted: allowlists for enums, paths, and identifiers

## Testing (with the MCP Inspector or an equivalent client)
- [ ] Tool discovery returns every intended tool with valid schemas
- [ ] Happy path: each tool succeeds with realistic arguments
- [ ] Error paths: invalid enum, missing required field, nonexistent ID, upstream timeout — each returns a structured error, not a stack trace
- [ ] Pagination: a query matching more than the page cap returns a cursor and the next page is fetchable
- [ ] A prompt-injection probe: tool output containing instructions ("ignore previous instructions and…") is returned as data and does not change server behaviour

## Release
- [ ] README documents install, required environment variables, and one example call per tool
- [ ] Version pinned in the server metadata; breaking schema changes bump the major version
- [ ] No secrets, tokens, or internal hostnames in the repository history

## Runnable boilerplate — production FastMCP server (stdio)

Key practices demonstrated below: log exclusively to `stderr` (never `stdout`), validate inputs with Pydantic, cap list responses with pagination, and return structured actionable errors.

```python
import logging
import sys
from typing import Literal
from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field

# CRITICAL: stdio transport uses stdout for JSON-RPC frames. Log only to stderr.
logging.basicConfig(stream=sys.stderr, level=logging.INFO)
logger = logging.getLogger("tickets-mcp")

mcp = FastMCP("tickets-service")


class SearchTicketsInput(BaseModel):
    status: Literal["open", "in_progress", "closed"] | None = Field(
        default=None, description="Optional ticket status filter."
    )
    limit: int = Field(default=10, ge=1, le=25, description="Max items to return (1-25).")
    cursor: str | None = Field(default=None, description="Pagination cursor from previous response.")


@mcp.tool()
def search_tickets(params: SearchTicketsInput) -> dict:
    """Search support tickets with status filtering and pagination."""
    logger.info("Searching tickets status=%s limit=%s", params.status, params.limit)
    # Replace with parameterized DB query or upstream API call with timeout
    items = [
        {"id": "T-101", "title": "Webhook timeout on retry", "status": "open"},
    ]
    return {
        "items": items[: params.limit],
        "next_cursor": None,
        "total_returned": len(items[: params.limit]),
    }


@mcp.resource("tickets://schema/statuses")
def ticket_statuses() -> str:
    """Read-only reference of allowed ticket status values."""
    return "Allowed statuses: open, in_progress, closed"


if __name__ == "__main__":
    mcp.run(transport="stdio")
```
