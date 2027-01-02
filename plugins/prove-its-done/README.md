# Prove It's Done

Stop a coding agent from claiming a task is finished until it shows evidence. Use when Claude Code says done but did not test, when you need to make Claude Code verify its work, when Codex should verify changes before commit, or when an AI agent reports false success. The skill requires a real-world success measure, real checks including a cold start, proof that a check can fail, no mock writes to production, a separate diff review, and an evidence table that marks anything unproven as UNVERIFIED.

## Workflows

- [prove-its-done](skills/prove-its-done/SKILL.md): Stop a coding agent from claiming a task is finished until it shows evidence. Use when Claude Code says done but did not test, when you need to make Claude Code verify its work, when Codex should verify changes before commit, or when an AI agent reports false success.

## Install and use

Start Claude Code with plain `claude`. Do not turn off approval prompts.

### Claude Code

```text
claude
/plugin marketplace add https://github.com/cimbolicproductions/apex-skills-free.git
/plugin install apex-prove-its-done@apex-skills-free
```

Then ask: "Use prove-its-done and do not claim this task is finished until the evidence table is filled."

You can also copy the skill folder to `~/.claude/skills/prove-its-done/` so that `SKILL.md` sits at `~/.claude/skills/prove-its-done/SKILL.md`.

### Codex

Download [prove-its-done.zip](https://github.com/cimbolicproductions/apex-skills-free/raw/main/desktop/prove-its-done.zip), unzip it, and place the `prove-its-done` folder in `~/.agents/skills/` or in the project's `.agents/skills/` folder. Restart Codex. Confirm the skill appears in `/skills`, then ask Codex to use prove-its-done before it says a change is done.

### Gemini CLI

Download the same ZIP, unzip it, and place the `prove-its-done` folder in `~/.gemini/skills/` or in the project's `.gemini/skills/` folder. The `.agents/skills/` alias also works. In a Gemini CLI session, run `/skills reload` and then `/skills list`. Ask Gemini to use prove-its-done and to end with the evidence table.

From a local checkout you can also run:

```text
gemini skills install ./plugins/prove-its-done/skills/prove-its-done --consent
```

## Tools and data

These are instructions for your AI agent. When invoked, the agent uses the tools and permissions available in your environment. Depending on the workflow, those instructions can ask it to read or write files, run commands, browse websites, or contact services. Review the selected skill before supplying data or granting access, and keep credentials and private customer information out of prompts.

This package declares no MCP server, hook, install command, or telemetry endpoint. It provides no Apex-hosted data storage. Your AI provider and any tools you choose to connect handle the information used during the task; their policies and your account settings apply.

## License

See [LICENSE](LICENSE) for this plugin's MIT terms. The marketplace contains products with different licenses; this folder's license applies to this plugin.

[Apex Skills](https://apexskills.dev) | [Source repository](https://github.com/cimbolicproductions/apex-skills-free)
