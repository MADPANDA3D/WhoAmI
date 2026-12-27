# Check a release candidate

## First candidate results

| Test | Observed result | Limit |
| --- | --- | --- |
| Core CLI on Linux, Python 3.14 | 13 tests passed | Other operating systems untested |
| Instruction discovery in a throwaway Git project | Codex CLI 0.179.0 and OpenCode 2.6.7 read the rendered AGENTS.md and the resume skill from the root and a nested directory | Offline file reads. Only Codex exposed the prompt in this check |
| FastMCP with Python SDK 1.30.0 | The local stdio client discovered one tool, accepted a known code and rejected an unknown one | Fictional data only |
| OpenSSH 10.6p2 in an isolated network namespace | The remote-mode test passed over loopback. The server rejected an unauthorized key, the client rejected a mismatched host key and the forced command held | No external deployment |

No live tracker or media service is required for these checks. Performance comparisons remain untested.

## Core workflow

From the repository root with Python 3.12+ and Git installed, run the standard-library tests.

```sh
python3 -m unittest discover -s tests -v
```

The tests create disposable directories. They cover setup, repeat runs, existing instructions, nested and sibling routes, workspace moves, an unknown checkout, selective context, invalid registry entries, linked paths, special files and Git exclusions. A skipped platform-specific case is an unverified case. Run the [two-project demo](setup.md#try-the-helper-in-a-disposable-folder) separately to inspect the output.

For a manual check, open a fresh client at the root and in a nested folder. Ask for the selected root, applicable constraints and the next authorized step. Use fictional records. Confirm the answer cites the intended project and leaves sibling notes alone.

## Optional example

From [the MCP skill directory](../skills/mcp-builder), with Python 3.12+ and uv available, run the following. The first call may download the official SDK and dependencies.

```sh
uv run --no-project --with 'mcp>=1.30,<2' python scripts/smoke.py
```

Expect tool discovery, a valid packet lookup and rejection of an invalid code. A live server requires its own [deployment checks](../skills/mcp-builder/references/server.md#verify-from-the-client).

## Before sharing

- Review the exact tracked files, ignored paths, commit authors, messages and reachable history. Inspect an archive from the intended commit, including hidden files.
- Check relative links, example commands, licenses and notices. Keep real handoffs, credentials, host details, service responses and generated artifacts out of the distribution.
- Test against a fresh export. Record tool versions and which cases actually ran. Verify the intended owner, visibility and revision before publishing.
- Separate file discovery from agent behavior. These checks cannot predict task accuracy, model cost or the effects of a live integration. The [research protocol](research.md#a-reproducible-pilot) is a proposal for testing those questions.
