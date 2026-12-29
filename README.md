# LDK Research Skills | Scientific Paper Review, Reproducibility & Writing for Codex and Claude

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**Evidence first. Claims second. Reproduce before release.**

Three MIT-licensed Agent Skills for scientific paper review, research reproducibility, research integrity, statistical and formula verification, graph digitization, academic writing, peer review response, and evidence-gated delivery. Designed for Codex, Claude Code, and compatible agent workflows.

| Skill | Use it to | Download |
| --- | --- | --- |
| **Paper Production** | Turn traceable evidence into a clear manuscript, reviewer response, or conference paper. | [ZIP](ldk-paper-production-v1.0.2-mit.zip) |
| **PhD Killer LDK** | Audit arithmetic, graph-level consistency, provenance, and conclusion-changing faults. | [ZIP](PhD_Killer_LDK_v1.1.1_MIT.zip) |
| **Delivery Closeout** | Bind end-to-end verification and final delivery to the exact artifact version. | [ZIP](ldk-delivery-closeout-v1.0.0-mit.zip) |

The tools flag reproducibility gaps and unsupported conclusions; they do not determine misconduct or certify scientific truth. Feedback, reproducible counterexamples, and documented issues are welcome.

## Discover and install the Agent Skills

Preview the skill instructions before installing. Choose the exact skill ID that matches your task. Installation is user-controlled; nothing is automatically installed by visiting this repository.

```sh
# Discover available skills without installing them (Vercel Skills CLI)
npx skills add korNobie/phd-killer-ldk --list

# Install one skill for a selected agent (project scope by default)
npx skills add korNobie/phd-killer-ldk --skill phd-killer-ldk -a codex
npx skills add korNobie/phd-killer-ldk --skill ldk-paper-production -a claude-code
npx skills add korNobie/phd-killer-ldk --skill ldk-delivery-closeout -a codex

# GitHub CLI: read first, then explicitly install if desired
gh skill preview korNobie/phd-killer-ldk phd-killer-ldk/SKILL.md
gh skill install korNobie/phd-killer-ldk phd-killer-ldk/SKILL.md --agent codex --scope project
```

Use [Vercel Skills CLI documentation](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) or [GitHub CLI Skill documentation](https://cli.github.com/manual/gh_skill_install) for supported client versions, optional commit pinning, and scope. To search the ecosystem, try `npx skills find "paper verification"` or `gh skill search reproducibility`. GitHub search indexing and directory listing can lag; no listing or ranking is guaranteed. The three source paths and ZIPs above remain available directly.

### Select by intended task

| Exact skill ID / source | Relevant tasks | Not a substitute for |
| --- | --- | --- |
| [`phd-killer-ldk`](phd-killer-ldk/SKILL.md) | paper review, scientific reproducibility, statistical audit, formula verification, plot digitization, claim-level research integrity | Formal misconduct finding or empirical data authentication |
| [`ldk-paper-production`](skills/ldk-paper-production/SKILL.md) | scientific writing, academic manuscript, peer review response, citation review, conference paper or poster | Author approval or journal acceptance |
| [`ldk-delivery-closeout`](skills/ldk-delivery-closeout/SKILL.md) | artifact quality assurance, regression testing, traceable research verification, reproducible delivery | Domain-specific qualification or unexecuted tests |

The `SKILL.md` metadata conforms to the [Agent Skills specification](https://agentskills.io/specification). Skill directories use standard top-level or `skills/` discovery paths. The bundled plot digitizer is a component of PhD Killer, not a fourth advertised standalone skill. No automated install-count boosting, forced activation or unsupported publisher endorsement is part of this project.


## PhD Killer LDK v1.1.1

Evidence-gated scientific paper verification and auditable graph reverse reconstruction.

- [Download current MIT skill ZIP](PhD_Killer_LDK_v1.1.1_MIT.zip)
- [Historical original ZIP, unchanged, predates license inclusion](PhD_Killer_LDK_v1.1.0.zip)
- [Source and skill instructions](phd-killer-ldk/SKILL.md)
- [Plot reconstruction and shared formula checks](phd-killer-ldk/references/plot-verification.md)

Includes the original offline LDK Plot Digitizer, pointwise formula checks, shared calibration, provenance checks, and public/synthetic regression controls.

The package passed 48 scalar fixtures, 40 plot fixtures, and 8 original digitizer replay controls. These tests do not estimate real-paper accuracy or authenticate measurements. Mathematical inconsistencies are not findings of misconduct. No research participants, private datasets, or company materials are included.

## LDK research skill suite

- **PhD Killer LDK**: claim, graph and evidence verification — [source](phd-killer-ldk/SKILL.md) · [MIT ZIP](PhD_Killer_LDK_v1.1.1_MIT.zip).
- **LDK Paper Production**: evidence-linked scientific manuscript production and review — [source](skills/ldk-paper-production/SKILL.md) · [skill ZIP](ldk-paper-production-v1.0.2-mit.zip).
- **LDK Delivery Closeout**: final-version evidence and deliverable checks — [source](skills/ldk-delivery-closeout/SKILL.md) · [skill ZIP](ldk-delivery-closeout-v1.0.0-mit.zip).

Each ZIP is a separate standalone skill. Use the installation steps below with its own folder and skill name. The scientific methods and results in this README refer specifically to PhD Killer LDK.

## Installation

This is a standalone Agent Skill for Codex and Claude, not a host-specific plugin.

- **Codex:** Extract the ZIP. Copy the `phd-killer-ldk/` folder into the skills directory supported by your Codex version (for example, `~/.agents/skills/` or a project's `.agents/skills/`). In versions using a configured Codex skills directory, use that directory instead. Invoke `$phd-killer-ldk` or select it from the skills list.
- **Claude Code:** Copy the same extracted folder into `~/.claude/skills/` (personal) or `.claude/skills/` (project). The final path must be `.../phd-killer-ldk/SKILL.md`; invoke `/phd-killer-ldk`.
- **Claude web / Cowork:** With skills and code execution enabled, open Customize → Skills, choose Create/Upload a skill, and select the ZIP. The ZIP contains one top-level skill folder. Availability and upload permissions depend on your account or organization. See [Claude's skills guide](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

Review the skill before enabling it. The package conforms to the [Agent Skills format](https://agentskills.io/specification); it is not an official OpenAI or Anthropic plugin, and host-side activation has not been tested.

### Offline verification

From the extracted skill folder:

```sh
python -I -B tests/run_benchmark.py
python -I -B tests/run_plot_benchmark.py
node assets/ldk-plot-digitizer/scripts/replay.cjs --self-test
```

Python is required for numeric verification. Pillow is required for the image adapter and the full plot benchmark. Node.js is optional for digitizer replay. SciPy is optional for `python -I -B tests/scipy_crosscheck.py`, the sampled numerical oracle check. No third-party packages are bundled. Dependency-limited checks are HOLD/UNRUN, not PASS. All fixture outcomes are scoped; they do not establish real-paper sensitivity, specificity, or data authenticity.

## License

Original source code and documentation are released under the [MIT License](LICENSE). A copy of the license is included in the skill ZIP. Third-party methods and factual public-reference controls are credited in [benchmark.md](phd-killer-ldk/references/benchmark.md) and [fixtures.json](phd-killer-ldk/tests/fixtures.json); upstream code, datasets, and trademarks retain their own rights. No upstream software is bundled.

The [prior MIT package snapshot](https://github.com/korNobie/phd-killer-ldk/tree/170be761b2b0ea1aa2e3c38fa30e369dac9a39c1) preserves the exact previous MIT ZIPs. This revision updates discoverability descriptions, version metadata and installer documentation only. The [previous repository snapshot](https://github.com/korNobie/phd-killer-ldk/tree/106232129f163f6820a3bccfa382adb977b6cc5d) preserves the original pre-license release history. The initial MIT update changed licensing and installation documentation, not the scientific checker or benchmark controls.
