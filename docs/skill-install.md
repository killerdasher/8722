# Project-local agent skill

Copy the entire skills/8722-review directory into the selected project's .agents/skills directory for Codex or .opencode/skills for OpenCode. Remove that copied directory to uninstall. Install the 8722 CLI separately in the environment the agent will use.

On December 23, 2026 Codex CLI 0.179.0 returned 8722-review as enabled through app-server skills/list for an isolated Git project. The reported path matched the installed SKILL.md. This verified discovery without requesting model output.

OpenCode 2.6.3 discovered the skill in .opencode/skills/8722-review on Windows. The test used a temporary Git project and a single loopback-only server. Its first GET /api/skill response was empty. A second read one second later returned the expected ID and skill body for that project. If discovery appears empty at startup, check the same running instance again. These checks exercised host discovery without sending a prompt to a model.

[Codex skills](https://developers.openai.com/codex/skills/) and [Codex app-server](https://developers.openai.com/codex/app-server/) and [OpenCode skills](https://opencode.ai/docs/skills/) and [Agent Skills](https://agentskills.io/specification)
