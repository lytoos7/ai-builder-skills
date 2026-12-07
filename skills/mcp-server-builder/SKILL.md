---
name: mcp-server-builder
description: Design and build Model Context Protocol (MCP) servers with clean tool schemas, read-only resources, input validation, and secure authentication. Use when the user asks to create an MCP server, expose an API or database to AI agents via MCP, choose stdio vs streamable HTTP transport, or debug MCP tool integration.
license: Commercial (see LICENSE)
---

# mcp-server-builder

Build clean, secure, agent-friendly MCP servers using minimal, high-signal tool surfaces.

## When to Use

- Creating a new MCP server in Python (FastMCP) or TypeScript (`@modelcontextprotocol/sdk`)
- Wrapping an internal REST API, database, or SaaS tool for Gemini, Claude, or Muse Code
- Choosing between `stdio` (local desktop/CLI) and Streamable HTTP (remote/team) transports
- Auditing an existing MCP server for schema quality, pagination, or security issues

## Steps

1. Choose transport and runtime:
   - Default to `stdio` for local developer tools and CLI integrations.
   - Use Streamable HTTP with OAuth/bearer auth for shared remote or cloud-hosted MCP servers.

2. Design a task-oriented surface (not a 1:1 raw REST dump):
   - Expose read-only reference data as MCP **Resources** and actions/queries as MCP **Tools**.
   - Keep tool count lean (5-12 cohesive tools); combine multi-step boilerplate calls into single ergonomic tools.
   - Validate all inputs strictly with Pydantic (Python) or Zod (TypeScript).

3. Return concise, structured tool outputs:
   - Cap list responses with explicit `limit` and `cursor` pagination so tool outputs never flood the agent context window.
   - Return structured error messages that explain how the agent can fix invalid arguments.

4. Harden security and test end-to-end:
   - Run through `references/mcp-design-checklist.md` (least-privilege credentials, path/SQL injection checks, read-only vs mutating annotations).
   - Verify tool discovery, valid calls, and error paths with the MCP Inspector before publishing.

## Gotchas

- Never log to `stdout` in a `stdio` MCP server; `stdout` carries JSON-RPC frames. Always send diagnostic logs to `stderr`.
- Never trust file paths or SQL fragments passed by an LLM without strict allowlists or parameterized queries.
- Avoid exposing destructive delete/drop tools without explicit confirmation guards or dry-run modes.
