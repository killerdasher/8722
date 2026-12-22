# Project-local agent skill

Copy the entire skills/8722-review directory into the selected project's .agents/skills directory for Codex or .opencode/skills for OpenCode. Remove that copied directory to uninstall. Install the 8722 CLI separately in the environment the agent will use.

On December 23, 2026 Codex CLI 0.179.0 returned 8722-review as enabled through app-server skills/list for an isolated Git project. The reported path matched the installed SKILL.md. This verified discovery without requesting model output.

OpenCode 2.6.3 returned an empty skill.list for an isolated Windows project using the documented project directory. Adding an explicit local skill source also returned an empty list. OpenCode integration on that installation remains unverified. The CLI works independently.

[Codex skills](https://developers.openai.com/codex/skills/) ? [Codex app-server](https://developers.openai.com/codex/app-server/) ? [OpenCode skills](https://opencode.ai/docs/skills/) ? [Agent Skills](https://agentskills.io/specification)
