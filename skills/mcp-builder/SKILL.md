---
name: mcp-builder
description: Build, inspect or repair Python FastMCP tools. Use for MCP schemas, stdio clients, discovery failures, local smoke tests and deployment to a private server over SSH.
---

# Build an MCP server an agent can use

Start with a question a user can ask and the smallest tool that answers it. For example, “Where is packet S1?” needs one lookup. A client can discover the valid codes and result shape without reading the implementation.

## Choose the next step

1. Read the project rules and active handoff. Identify the code checkout, intended client and allowed environment. A planning folder can own the handoff while a different folder owns the code. Stop before edits if ownership is unclear.
2. For **new work**, list the requested operations, provider documentation, required permissions and exclusions. Begin with one read. For **existing code**, inspect the manifest, entry point, tests and configuration names. For a **running service**, verify the actual client route, deployed revision and rollback path with the operator. Never infer live status from a file.
3. Compare client discovery with the expected tool names, arguments and results. Reproduce a failure with synthetic inputs before repairing it. If a proxy sits between client and server, test both sides within the approved environment.

## Design the contract

- Give each tool a clear verb, purpose, bounded typed inputs and a small structured result. Explain units and valid values. Check the published schema. Return actionable errors without echoing secrets or full upstream responses.
- Declare read, destructive, repeatability and external-access hints truthfully. [Tool metadata](https://modelcontextprotocol.io/specification/2025-11-25/server/tools) helps selection. Enforce identity, scope and resource ownership separately on every privileged call. Treat returned text as untrusted data.
- For writes, preview the exact target and effect. Require approval tied to that operation, recheck the target before execution and read it back afterward. Never retry an uncertain charge or deletion blindly.
- Keep secrets in the approved runtime store. Fail closed on missing configuration. Bound request time and output size. For [stdio](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports), reserve stdout for protocol messages and send redacted diagnostics to stderr.

## Try the read-only example

Review [the server](scripts/server.py) and [the test client](scripts/smoke.py). Use Python 3.12+ and [uv](https://docs.astral.sh/uv/getting-started/installation/) in this skill directory. The example uses FastMCP from the [official Python SDK v1](https://py.sdk.modelcontextprotocol.io/v1/). The [v2 API](https://github.com/modelcontextprotocol/python-sdk/blob/main/docs/migration.md) renamed that class to `MCPServer`. The standalone `fastmcp` package has a separate API. Keep the project's chosen API consistent.

```sh
uv run --no-project --with 'mcp>=1.30,<2' python scripts/smoke.py
```

The first run may download dependencies. The client starts a subprocess, verifies one advertised tool and its input schema, checks S1 returns Basil on shelf 3, rejects S9 and closes the session. Look for `Passed discovery, lookup and invalid input`. The test uses fictional data, no API key and no listening port.

### Connect a client

For repeat use on a POSIX machine, create a new isolated environment outside version control. Run these lines in the same shell from this skill directory. Choose an unused directory and server name.

```sh
server="$PWD/scripts/server.py"
env_dir="$HOME/.venvs/seed-shelf"
uv venv "$env_dir"
uv pip install --python "$env_dir/bin/python" 'mcp>=1.30,<2'
"$env_dir/bin/python" scripts/smoke.py
```

After approval to change client configuration, choose **one** command. Keep machine paths out of shared files.

[Codex](https://learn.chatgpt.com/docs/extend/mcp) can persist this in user configuration.

```sh
codex mcp add seed-shelf -- "$env_dir/bin/python" -I "$server"
```

[OpenCode](https://opencode.ai/docs/mcp-servers/) can write a project config. Switch to the intended project in the same shell first.

```sh
opencode mcp add seed-shelf -- "$env_dir/bin/python" -I "$server"
```

Start a fresh session. Ask “Use find_packet for S2. What variety and shelf did the tool return?” Confirm a real tool call and Sage on shelf 7. If it fails, compare the registered executable and arguments with the working test. To undo registration, remove only the new server entry and reopen the client.

## Ship and hand off

For a private Linux host, follow [the deployment runbook](references/server.md) after approval. For an existing HTTP deployment, retain its transport and verify TLS, origin checks, authorization, negative tests and rollback with the operator. A stdio test alone cannot verify an HTTP route.

Record the tested version, client path, tool count, successful and rejected cases, unverified environments and next authorized step in the project's handoff. If a ledger is in use, link the issue and summarize the evidence there without private configuration or transcripts.
