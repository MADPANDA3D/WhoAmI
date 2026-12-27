# Pair a handoff with an issue

A handoff answers “What did the last session observe?” A ledger answers “What work is still owed, and who owns it?” Use a local task list, an existing issue tracker or just the handoff for a small solo project. WhoAmI makes no automatic calls or updates.

## Try it without a service

Put this fictional issue in a disposable project's `.whoami/TASKS.md` and add a row in `CONTEXT.md` pointing export tasks there.

> **DEMO-17 · Preserve quoted fields**
> - Owner — export maintainer. Status — in progress.
> - Acceptance — reading `"red, green",2` returns exactly two fields and preserves the comma. Ordinary rows must still pass.

Use this as the current handoff.

> **DEMO-17 · Parser**
> - Verified — the simple two-column case passed. The quoted row produced three fields.
> - Open — quoted values still fail. Local test changes only.
> - Next — add a regression case for the comma and inspect the splitter. No release authorized.

Ask a fresh agent to name the missing check and propose the smallest next step. It should distinguish the observed failure from a suspected cause. If the issue says “done” and the failure still reproduces, keep both observations, verify the revision and flag the mismatch before changing status.

## Use Linear instead

1. Choose an existing team and project you are authorized to access. Find the real issue and verify its key, assignee, scope, acceptance criteria, dependencies and status. The example key above is fictional.
2. Put just the issue key and relevant local evidence in the handoff. Add a task-index row such as “Export → linked issue and parser tests → verify quoted and ordinary rows.” Avoid copying private issue bodies or maintaining a second status board.
3. On resume, read the current issue and compare it with the working tree and targeted tests. If offline, say when status was last checked and leave it unconfirmed. Continue only independent work that is already authorized.
4. For a write, show the intended change, obtain permission, use an appropriately scoped connection, then read the issue back. Close only when its acceptance criteria are verified. An issue assignment never authorizes spending, publication or deployment.

### Optional read-only connection

A human can open the issue in Linear. If you prefer agent access, [Linear's official MCP server](https://linear.app/docs/mcp) offers a read-only endpoint. Check your organization's rules and the target configuration first. Run only the commands for your client, with an unused connection name. These change client settings and may open a browser for sign-in.

**Codex CLI**

```sh
codex mcp add linear-read --url https://mcp.linear.app/mcp/readonly
codex mcp login linear-read
```

**OpenCode**

```sh
opencode mcp add linear-read --url https://mcp.linear.app/mcp/readonly
opencode mcp auth linear-read
```

Review the consent screen yourself. Check the workspace and the requested scope. Ask for a known issue's title and state and compare with Linear. Do not test permissions by attempting a write. If access fails, use the manual route. Keep tokens out of files and prompts. To disconnect, revoke the authorization and remove just the added connection from the client configuration.

See [Linear issue properties](https://linear.app/docs/issue-properties-home), [Codex MCP](https://developers.openai.com/codex/mcp/) and [OpenCode MCP](https://opencode.ai/docs/mcp-servers/) for current details.
