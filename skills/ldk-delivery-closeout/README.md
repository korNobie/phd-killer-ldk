# LDK Delivery Closeout

A portable, instruction-only skill for evidence-based completion of code, documents, presentations, and experiment designs. It distinguishes implementation, execution, verification, and delivery; retains failures; and binds acceptance to the exact delivered version.

## Install in Codex or Claude Code

Copy the entire `ldk-delivery-closeout` directory, including [SKILL.md](SKILL.md), into the appropriate skills directory. Use the project location for one repository or the user location for all local projects.

| Client | Project location | User location |
|---|---|---|
| Codex | `.agents/skills/ldk-delivery-closeout/` | `~/.agents/skills/ldk-delivery-closeout/` |
| Claude Code | `.claude/skills/ldk-delivery-closeout/` | `~/.claude/skills/ldk-delivery-closeout/` |

Start a new session in the intended project and confirm the skill is recognized. In Codex, explicitly refer to `$ldk-delivery-closeout`; in Claude Code, invoke `/ldk-delivery-closeout`. Both clients can also select eligible skills based on the task.

Example prompt: "Use the delivery-closeout skill to verify the current artifact against its acceptance criteria and report remaining gaps before delivery."

For current discovery and invocation details, consult the official [OpenAI skill authoring and installation documentation](https://learn.chatgpt.com/docs/build-skills), [OpenAI skill evaluation guide](https://developers.openai.com/blog/eval-skills), and [Claude Code skills documentation](https://code.claude.com/docs/en/skills).

## Validation and limitations

This package is self-contained. It requires no scripts, runtime dependencies, credentials, or bundled datasets. Its entry point uses portable skill frontmatter. No cross-client installation or runtime behavior, model benchmark improvement, or empirical scientific result is claimed by publishing this instruction file. Exact artifact and test evidence are required when the workflow is used. Existing task authorization and domain-specific acceptance criteria remain in force.

## License

MIT; see [LICENSE](LICENSE).
