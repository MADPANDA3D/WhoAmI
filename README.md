# WhoAmI

**Pick up a project in a fresh agent session.** Keep a small map of your projects, a short handoff in each one and a way to check what the last session actually proved.

Start in Codex, continue in OpenCode, or use any assistant that can read and write local files. The basic setup is Markdown. No service, account, database or background process is required by WhoAmI.

## Watch WhoAmI in action

https://github.com/user-attachments/assets/73c0af90-efb2-45f9-8ec6-88c2faadc259

<details>
<summary>Read the 42-second transcript</summary>

New chat? WhoAmI helps your agent pick up where you left off.

Open your project in Codex or OpenCode. Then copy and paste the prompt.

Your agent checks the index and finds the right project, even with similar folder names. It reads your rules and the latest handoff, then looks up just the notes it needs.

Say you're exporting stock counts. Zero came through correctly. What if the count was missing?

In a fresh chat, the agent checks the file. A blank became zero. That's the next test.

Find WhoAmI on GitHub. Copy the prompt and try it.

</details>

## Copy this into your agent

Open the **folder you want to organize**. An empty directory works. If you have several projects, name the ones you want included. Paste the whole block.

```text
Set up WhoAmI here using local files only. First identify the real workspace,
project roots, existing instructions and Git state. Use this folder as the
single project unless I named others. Ask if ownership or scope is unclear.
Preserve existing work. Never follow links to write files. Show conflicts
and proposed merges instead of replacing instructions or hiding old notes.

In .whoami/ create GLOBAL.md for shared preferences, STANDARDS.md for safety
and verification, and PROJECTS.md headed "# Projects". List one project per
line relative to the workspace root, like - `.` or - `apps/site`.
In each project create .whoami/ with
CONTEXT.md (task → evidence → check), HANDOVER.md (verified state, open work,
limits and next step), MEMORY.md (decisions) and BUGS.md (reproductions).
Ignore new notes with a * in each .whoami/.gitignore. Check for tracked
notes first. Keep secrets and personal data out. Never invent project facts.

In each project's AGENTS.md point to the shared index by relative path.
On start, resolve real paths, choose the deepest whole-directory match,
stop on unknown checkouts, read shared and applicable local rules plus the
current handoff, then only relevant notes. Verify against live evidence.
On exit, preserve prior history and record checks, gaps and the next step.
Test routing and Git exclusions. Report files and pending merges. Do not
commit, install tools, publish, spend credits or change global settings.
```

Then open a **fresh session** in the project and try this.

> Resume read-only. Which project owns this folder? What was last verified, what is still uncertain, and what can you do next? Show the files you used.

On a new project, “no checks recorded” is the right answer. If the agent cannot point to the local handoff, check [instruction discovery](docs/setup.md#codex-and-opencode).

## What the next agent sees

```text
workspace/
├── .whoami/                 shared preferences, safeguards and project index
├── orchard/
│   ├── AGENTS.md            how to start and finish here
│   ├── .whoami/             task index, handoff, decisions and defects
│   └── reports/             existing work stays where it is
└── orchard-old/
    ├── AGENTS.md
    └── .whoami/             separate history
```

From `orchard/reports`, the agent follows the `orchard` route. Its handoff says the exporter preserved a count of zero. A reopened issue asks about missing counts. The agent can test that one case without reading the other project's notes. [Walk through the evidence](docs/research.md#a-synthetic-interruption).

**Privacy boundary.** Keep these notes local. A Git ignore rule cannot hide previously tracked files, prevent cloud sync or limit what an agent can access. Use separate permissions or workspaces for different trust boundaries. Review what your client sends to its model.

## Choose what you need

| Goal | Start here |
| --- | --- |
| Create the exact templates, add projects or check a move | [Setup and optional Python helper](docs/setup.md) |
| Give an agent a reusable routine | [Resume](skills/whoami-resume/SKILL.md) · [Handoff](skills/whoami-handoff/SKILL.md) · [Install a skill](docs/setup.md#optional-skills) |
| Pair local evidence with an issue tracker | [Linear example and offline fallback](docs/ledger.md) |
| Build a tool and run it locally or on a server | [Python FastMCP skill](skills/mcp-builder/SKILL.md) · [Server runbook](skills/mcp-builder/references/server.md) |
| See how an agent chooses a media tool and stops for a quote | [Higgsfield walkthrough](docs/higgsfield.md) |
| Understand the design, ICM comparisons and proposed evaluation | [Research note](docs/research.md) |

[MIT license](LICENSE) · [Sources and reuse](docs/sources.md) · [Verification](docs/verification.md)
