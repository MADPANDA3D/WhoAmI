# Using Higgsfield with WhoAmI

Higgsfield can turn a brief into an image, video, 3D asset or audio clip. Its tools run jobs on a hosted service. WhoAmI keeps the brief, spending limits and next step available when a different agent picks up the work.

## Connect once

For a coding agent with terminal access, review the [official CLI](https://github.com/higgsfield-ai/cli) and install it with npm if you want a global installation. Complete sign-in yourself in the browser.

```sh
npm install -g @higgsfield/cli
higgsfield auth login
higgsfield model list
```

Seeing the catalog verifies discovery without creating media. Check the billing workspace with `higgsfield workspace --help` and the commands it lists. If your agent supports skills, you can also review and install the [official skills](https://github.com/higgsfield-ai/skills) with `npx skills add higgsfield-ai/skills`. Choose the intended agent and scope in the installer.

For a client with remote MCP support, follow the [connector guide](https://higgsfield.ai/creator-hub/help-center/integrations/what-is-higgsfield-mcp) to add `https://mcp.higgsfield.ai/mcp`, sign in and inspect available tools. One connection is enough. [CLI generations use credits](https://higgsfield.ai/creator-hub/help-center/integrations/how-do-i-access-higgsfield-via-cli). Check the actual connection and plan before assuming a job is free.

## Try a quote first

Link the brief and this guide from the media row in `.whoami/CONTEXT.md`. Include this rule in the project's `AGENTS.md`.

> Show the quote and wait for explicit approval before each paid call, including retries and variations. If the cost is unknown, stop.

Try this request in that project.

> Quote one square illustration of a yellow paper boat on blue felt for a workshop poster. Use only this description. Stop before generation.

1. Read the project rules and `.whoami/HANDOVER.md`. If a job already exists, check its status first. If the user only wants help writing a prompt, stay local.
2. A new illustration needs a text-to-image model. For a different task, such as reframing a clip, inspect `higgsfield workflow list` and `higgsfield workflow get reframe`. Check the live [model parameters](https://github.com/higgsfield-ai/cli/blob/main/MODELS.md) before choosing. Ask before sending private prompts or reference files, even for pricing.
3. With the example model available, request a [cost estimate](https://higgsfield.ai/blog/higgsfield-cli). This sends the sample text to Higgsfield.

```sh
higgsfield model get nano_banana_2
higgsfield generate cost nano_banana_2 --aspect_ratio 1:1 --resolution 1k --prompt "A yellow paper boat on blue felt, cut-paper illustration, no lettering"
```

**Stop here for this request.** Show the exact prompt, billing workspace, model, size, output count and quoted total in credits. If pricing is unavailable or unclear, leave the job unsubmitted.

## Resume without paying twice

If the user later approves the exact job, recheck the quote and change only `cost` to `create` for one submission. If anything changes, get fresh approval. Keep the job ID in a private record.

On timeout, check `higgsfield generate get JOB_ID` or look for the job in Assets. If submission is uncertain, pause. After completion, inspect the composition, dimensions and lettering before offering the result for review. Publishing needs separate approval.

A sample handoff after the quote might read as follows.

> Poster illustration · Quote checked for one square image. No job submitted. Recheck price and ask before spending. Publication pending.

Keep tokens, signed URLs and private account details out of shared files. The [CLI](https://github.com/higgsfield-ai/cli/blob/main/LICENSE) and [skills](https://github.com/higgsfield-ai/skills/blob/main/LICENSE) carry MIT licenses. This guide links to both. The hosted service has [separate terms](https://higgsfield.ai/terms-of-use-agreement).
