# LDK Paper Production

An evidence-first Agent Skill for drafting, revising, and reviewing scientific and engineering manuscripts, conference posters, and responses to reviewers. It helps keep claims traceable to evidence, distinguish synthetic results from measurements, and separate scientific review, format validation, and submission decisions.

## Install

Copy this entire `ldk-paper-production` directory, including its `references/` folder, from the release into one of the skills directories that your agent supports. Choose either user-wide or project scope. If a directory of the same name already exists, inspect its version and back it up before replacing it.

| Agent | Personal scope | Project scope |
| --- | --- | --- |
| Codex | `~/.agents/skills/ldk-paper-production/` | `.agents/skills/ldk-paper-production/` |
| Claude Code | `~/.claude/skills/ldk-paper-production/` | `.claude/skills/ldk-paper-production/` |

Here `~` means your home directory. Project paths are relative to the repository's root. Restart or open a fresh session if the new skill is not discovered automatically. No additional Python package, plugin, MCP server, network access, or build step is required by this skill. The ability to render a paper, recompute an experiment, or obtain independent review depends on your own environment and permissions.

Official installation and activation documentation: [Codex skills](https://developers.openai.com/codex/skills) and [Claude Code skills](https://code.claude.com/docs/en/skills).

## Use

In Codex, invoke `$ldk-paper-production` in a prompt or select the skill if your interface supports it. In Claude Code, invoke `/ldk-paper-production`. Both agents may also select it automatically for matching tasks.

Example request:

> Use this skill to audit the current manuscript against the supplied source, results and reviewer comments. Freeze the input version and evaluation criteria, identify unsupported claims, verify arithmetic and comparator fairness, revise only the authorized scope, and record what was actually checked. Do not send or submit anything.

## Contents

- [SKILL.md](SKILL.md): core research-writing and production workflow.
- [Review and release checklist](references/review-and-release.md): evidence ledger, independent review and release gates.
- [Synthetic worked example](references/synthetic-example.md): invented examples illustrating denominator preservation, positive controls and unit consistency.

The skill does not establish scientific validity, guarantee acceptance, prove misconduct, or grant permission to send, share, or submit manuscripts. Original experimental evidence and venue-specific policies still matter.

## License

This release's original instructions and synthetic example are available under the [MIT License](LICENSE). Third-party papers, figure assets, data, templates, software, and venue policies are not included or relicensed by this project.
