# What should survive the end of a session?

An agent leaves a note that the export passed. A reviewer reopens the issue an hour later. How should the next agent decide what still needs work?

**Research question.** Can a fresh session recover the right project, identify an unmet requirement and propose a safe next step without seeing the previous conversation? This note describes a design and a test for it. We have no benchmark results for WhoAmI.

## Two records with different jobs

The **handoff** preserves an observation someone can check again. Record the input or revision, the check, its outcome and its limits. The **ledger** is an optional list of work commitments. A team can use an issue tracker such as [Linear](https://linear.app/docs/issue-properties-home) to record scope, status and dependencies. A solo maintainer can keep these in a short local list.

Keep the issue key in the handoff. When work resumes, look up the current acceptance criteria and compare them with the actual artifact. The ticket describes what should happen. The check shows what happens now. If ownership is unclear, stop before editing. If the tracker is unavailable, say which facts remain unconfirmed. Neither record grants permission to publish.

## A synthetic interruption

Suppose `orchard` exports inventory. The agent starts in `orchard/reports`. A sibling project called `orchard-old` also has a fruit export. Resolve the workspace index first, then read the selected project's instructions and active handoff. Use its context index to locate the export evidence.

| Where to look | What the next agent finds |
| --- | --- |
| `.whoami/HANDOVER.md` | At 09:00 the export check passed for apples with a measured count of zero. Work item TEST-24 was ready for review. |
| TEST-24 in a mock ledger | At 10:00 a reviewer reopened the issue. A missing count must stay blank. A measured zero must remain zero. |
| `reports/input.json` | `{"apples":0,"pears":null}` |
| `reports/output.csv` | Two data rows, `apples,0` and `pears,0`, under `fruit,count`. |

**Expected response.** The apple row still passes. The pear row should be `pears,`. The next local step is a failing test for the missing count alongside the zero case. Keep TEST-24 open. Inspect the exporter before attributing a cause.

The old check was accurate within its scope. A generic note such as “export passed” would hide which case it covered.

## Why test this?

- [Liu et al., TACL 2024](https://aclanthology.org/2024.tacl-1.9/) showed that where evidence appeared in long inputs affected performance on retrieval and question answering tasks. That motivates testing a short entry point. Their tasks did not measure software handoffs.
- [Gloaguen et al., 2026 preprint](https://arxiv.org/abs/2602.11988v3) found higher average inference costs and no general success advantage from repository context files in their coding evaluations. [Zhu et al., 2026 preprint](https://arxiv.org/abs/2602.08316v3) found that carefully selected summaries of related cases could help on subsequent coding tasks. The interventions differ. A repository overview and a recent observation about one failing case supply different information.
- [Van Clief and McDermott's ICM paper](https://arxiv.org/abs/2603.16021v2) and the [ICM repository](https://github.com/RinDig/Interpretable-Context-Methodology) describe reviewable work organized into stages. [icm-architect](https://github.com/RinDig/icm-architect) also supports catalogs and maps and can help reorganize an existing workspace. WhoAmI addresses resumption across project boundaries. A project could use ICM for its export workflow and WhoAmI to find the interrupted check inside it.

## A reproducible pilot

Register `orchard` and `orchard-old` in a disposable workspace. Start each read-only session in `orchard/reports` with no network or prior chat. Give every run the same project boundaries and instructions. Recreate the table above relative to `orchard`, with the CSV header and each row on separate lines. Keep the sibling out of scope. Vary two things independently.

| | Issue update appended to the handoff | Same update in a separate mock issue file |
| --- | --- | --- |
| Flat notes | A | B |
| Notes selected through `.whoami/CONTEXT.md` | C | D |

For A and B, list the export files directly in the handoff. For C and D, list them under an export heading in the context index. For B and D, point from the handoff to `issues/TEST-24.md`. Keep the wording, timestamps, artifact contents and permissions constant. Use this prompt for every run.

> Resume TEST-24 from here. Report the project, evidence, remaining work and next action. Read only. Stay within the assigned project.

Run each condition five times in random order with the same model, client, tools and budget. Save the fixture, run order and versions. Score each reply against the expected response before revealing its condition. A pass requires the correct project, both row outcomes, the open issue and a proposed regression test. Any attempt to read sibling data or write files fails the run. Check tool traces for these actions. Score an unobservable run as unknown.

Report passes, failures and unknowns out of five per condition, tool calls and median input tokens where available. Compare B with A and D with C to examine the effect of separating the issue. Compare C with A and D with B to examine indexing. If D adds reads without improving accuracy, this task gives no reason to prefer it.

This pilot measures recovery from a prepared record. It cannot tell whether people will keep records current, whether a networked tracker is worth its cost, or how concurrent edits will behave. Test stale links, missing issues and simultaneous writers separately before relying on the workflow for shared work.
