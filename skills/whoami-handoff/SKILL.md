---
name: whoami-handoff
description: Close a WhoAmI session with verified evidence, outstanding work and a safe next action for another agent.
---

# Leave a handoff

1. Confirm the routed project and reread its handoff for concurrent changes. Reconcile with current diffs, tests and any linked issue. Never overwrite another worker's update.
2. Keep the current summary short. Preserve the previous dated summary under History, with unresolved work still visible at the top.
3. Record the date, task, issue key if relevant, what changed, verification command and observed result, skipped checks, owner, approval limits and one concrete next step. Separate observations from assumptions.
4. Add only durable decisions to MEMORY.md and reproducible failures to BUGS.md. Mark superseded entries. Avoid raw logs, private URLs, credentials and customer data.
5. Check the resulting diff and privacy of the files. Update an external ledger only with permission and verify the resulting state. Report any local-only changes and disagreements.

Example — DEMO-17, CSV export. The fixture now contains a comma. The parser test still fails on quoted values. Next, inspect the field splitter. No release authorized.
