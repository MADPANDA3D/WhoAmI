# Set up a workspace

The [paste-in prompt](../README.md#copy-this-into-your-agent) works on its own. For identical files across projects, use the optional helper below **instead of running both setups**. The helper checks for the exact supplied instruction block. A hand-written equivalent can work perfectly well and still require manual review.

## Choose the boundary

Start in a trusted directory where you have permission to write. Inspect the current folder, repository root, existing instructions, ignore rules and pending edits first. If this is the wrong checkout or you cannot tell which project owns it, stop. Keep personal notes out of synchronized or shared folders.

- **One project** — use its existing root as the workspace. Shared and local files live together under one `.whoami/`. Use one bullet containing the current directory (`.`) in backticks.
- **Several projects** — use their common parent as the workspace. Register each real project folder. The parent only needs shared files. Open your agent in the project you intend to use.
- **Separate repositories or restricted clients** — if the agent cannot read a common parent, use one workspace per checkout. Keep the client's sandbox intact. A fresh clone needs its own local notes.
- **Existing system** — compare [the templates](../templates) with what is already present. Keep one authoritative record per purpose. If paths or rules conflict, review a proposed change with the owner. Leave old material in place.

## Try the helper in a disposable folder

Download or clone this repository separately. Review [the script](../scripts/whoami.py) and templates. Start in the repository root in a POSIX shell with Python 3.12+ and Git for Git workspaces. These commands use no third-party Python packages.

```sh
tool="$PWD/scripts/whoami.py"
demo=$(mktemp -d)
mkdir -p "$demo/orchard/reports" "$demo/orchard-old"
python3 "$tool" init "$demo" orchard orchard-old
python3 "$tool" check "$demo"
python3 "$tool" route "$demo" "$demo/orchard/reports"
printf '\n## Export\nKeep zero counts.\n' >> "$demo/orchard/.whoami/MEMORY.md"
python3 "$tool" context "$demo" "$demo/orchard/reports" export
```

Expect two checked projects, a route ending in `/orchard`, required reading and a line number in that project's memory. The lookup uses a case-insensitive literal substring. It prints locations, leaving you to open the relevant sections. If there is no match, consult the local task index and try another term. Use non-sensitive terms because shell history can retain arguments.

For a single real project, keep `tool` set as above, change into the confirmed project root, then run the following.

```sh
python3 "$tool" init .
python3 "$tool" check .
```

Only `init` writes files. It creates missing files exclusively and prints their paths. It can create notes and still return a review request for existing instructions. Review the proposed block, reconcile any conflicting rules and keep existing guidance. If you intentionally customize the block, verify it manually. A root `AGENTS.override.md` requires human review. A pre-existing `CLAUDE.md` can change which instructions a client discovers, so the helper avoids introducing an `AGENTS.md` that would shadow it.

Run with no competing writers. A filesystem error may leave a partial setup. Inspect the reported paths and repeat `init` to fill gaps after resolving conflicts. For rollback, compare the creation list with current files. Preserve later edits and move only confirmed new, unused files to a private backup. Restore any hand-merged instructions from the reviewed diff.

## Index and routing

For the demo above, `.whoami/PROJECTS.md` contains exactly this structure.

```markdown
# Projects

- `orchard`
- `orchard-old`
```

Paths are relative to the workspace, using forward slashes. The helper accepts `.` or existing directories with names starting with a letter, number, underscore or hyphen. Internal spaces and dots are allowed. Use one entry per root. Avoid links, parent traversal, absolute paths and duplicate entries. To add a nested project, review and add its line, for example another bullet with `orchard/api` in backticks, then rerun `init` on the workspace without a project list.

Resolve the target directory and choose its deepest registered ancestor, including an exact match. A separate, unregistered Git checkout stops the search. A similarly named sibling cannot match by prefix. Check that both the target and its real location are in scope. If a workspace moves as a unit, its relative paths still work. If one project moves, update the index and its relative loader path, then check both routes and reopen each client.

The default files have specific jobs.

| File | When to read or update |
| --- | --- |
| [GLOBAL.md](../templates/shared/GLOBAL.md) and [STANDARDS.md](../templates/shared/STANDARDS.md) | Shared working preferences and constraints at every start |
| [AGENTS.md](../templates/AGENTS.md.in) | Per project, always. Replace `{{shared}}` with the relative path to the shared .whoami directory when installing by hand |
| [CONTEXT.md](../templates/project/CONTEXT.md) | Always. Add routes to the actual source, checks and approval rules for your tasks |
| [HANDOVER.md](../templates/project/HANDOVER.md) | Read the current section, preserve previous summaries and other owners' open work on exit |
| [MEMORY.md](../templates/project/MEMORY.md) and [BUGS.md](../templates/project/BUGS.md) | Read relevant dated sections, update only on durable findings |

## Codex and OpenCode

[Codex instruction discovery](https://developers.openai.com/codex/guides/agents-md/) considers global rules and the path from the project root to the working directory. An override can take precedence at the same level. [OpenCode instructions](https://opencode.ai/docs/instructions/) can include global, parent and nested guidance. Inspect the rules that apply in your installed version. You can leave global settings alone.

Start a fresh session at the project root. Ask for the resolved project, rule files, one open item and the verification step, with no edits. Repeat from a nested directory. If discovery differs, open the project root and explicitly ask the agent to read its `AGENTS.md` and follow the index. Check for overrides, disabled project guidance and inaccessible parents. No Markdown convention can guarantee that a model will obey it.

## Optional skills

Review the [skill folders](../skills). Each has a `SKILL.md` entry point. Copy the complete folder for just the skill you want into `.agents/skills/` inside a trusted project. Keep the original directory name. Check for existing names and links first. Never overwrite another skill with the same name. Review the diff before sharing any instructions or executable code.

For example, install `.agents/skills/whoami-resume/SKILL.md`. Reopen the client and ask it to use `whoami-resume` for a read-only restart. If the skill is unavailable, point to the reviewed file explicitly. See [Codex skills](https://developers.openai.com/codex/skills/) and [OpenCode skills](https://opencode.ai/docs/skills/) for discovery and permissions. Remove only your added folder to uninstall.

## Check privacy

A new `.whoami/.gitignore` contains just `*`. In a Git project, run these checks from each relevant root, including any enclosing workspace repository.

```sh
git ls-files -- .whoami
git check-ignore -v .whoami/HANDOVER.md
git status --short --untracked-files=all
```

Expect no tracked notes and a matching ignore rule. A generic project `AGENTS.md` may appear in status. If it refers to private local files, keep it local or agree on an onboarding process first. Inspect any outer repositories separately. Stop if private files are tracked or exposed. The helper never removes them from Git or rewrites history.
