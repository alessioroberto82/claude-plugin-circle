# circle-ios

Platform-review companion for [claude-plugin-circle](https://github.com/alessioroberto82/claude-plugin-circle). Run a standalone review with `/circle-ios:ios-review <PR>` in Claude Code or select `$circle-ios:ios-review` and provide the PR in Codex.

## Install

```bash
claude plugin marketplace add alessioroberto82/claude-plugin-circle
claude plugin install circle-ios@circle
```

Codex (after adding the repository marketplace):

```bash
codex plugin marketplace add /path/to/claude-plugin-circle
codex plugin add circle-ios@circle
```

Start a new Codex thread after installation. Plugin manifests are in `.claude-plugin/` and `.codex-plugin/`; the review skill is shared.

Core `/circle:init` does **not** scan this companion's `deps-manifest.yaml`, so install the optional dependencies directly with the commands listed below.

## Dependencies

All optional. The skill degrades gracefully when missing.

- **Cupertino MCP** — Apple documentation lookup (`brew tap mihaelamj/tap && brew install cupertino`)
- **SwiftUI Expert** — SwiftUI patterns and best practices
- **Swift LSP** — Swift language server
- **Swift Concurrency** — async/await, actors, Sendable
- **Swift Testing Expert** — Swift Testing framework (`#expect`, `#require`)

See `resources/deps-manifest.yaml` for the Claude Code commands.

For Codex:

```bash
codex plugin marketplace add AvdLee/SwiftUI-Agent-Skill
codex plugin add swiftui-expert@swiftui-expert-skill
codex plugin marketplace add AvdLee/Swift-Concurrency-Agent-Skill
codex plugin add swift-concurrency@swift-concurrency-agent-skill
codex plugin marketplace add AvdLee/Swift-Testing-Agent-Skill
codex plugin add swift-testing-expert@swift-testing-agent-skill

# Apple documentation: one of these is enough
codex mcp add cupertino -- cupertino serve   # after the brew install above
codex mcp add sosumi --url https://sosumi.ai/mcp
```

Swift LSP is a Claude Code plugin and has no Codex command here.

## Permissions in Codex

The review runs `gh`, which needs network access, and saves its report in `~/.circle/`, outside the repository. Codex's default `workspace-write` sandbox has network access off and asks before writing outside the workspace, so approve those requests when they appear. If you decline the write, the review is shown but not saved.

## Simulator captures for test evidence

`circle:qa` can add screenshots to its test evidence when you accept visual checks. It takes the capture commands from your project's `~/.circle/projects/<project>/config.yaml`:

```yaml
agents:
  qa:
    extra_instructions: |
      For visual checks, use the simulator <name or UDID> with the app built from the code under test:
      - install and launch: xcrun simctl install <UDID> <path to .app>; xcrun simctl launch <UDID> <bundle ID>
      - reach the screen: xcrun simctl openurl <UDID> <deep link>, or a UI test that stops on it
      - capture: xcrun simctl io <UDID> screenshot <file>.png
      - reduce: sips -Z 1000 <file>.png
```

With circle-factory and one simulator per item, name the simulator `circle-<item ID>`.

## Model and effort

No key in Circle's `config.yaml` sets these. The host decides:

- **Claude Code** uses the skill's own settings, `sonnet` at `medium` effort, whatever you choose with `/model` or `/effort`. To change them, set environment variables before you start Claude Code. They also affect your other work:
  - Model: `CLAUDE_CODE_SUBAGENT_MODEL=<model>` with `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` puts [every subagent](https://code.claude.com/docs/en/sub-agents#run-every-subagent-on-one-model) on that model (Claude Code 2.1.257 or later).
  - Effort: `CLAUDE_CODE_EFFORT_LEVEL=<level>` sets the level for the whole session, subagents included.
- **Codex** ignores the skill's settings and uses the session's model and reasoning effort: set them with `/model` before you start.

## How dispatch works

The core `circle` plugin's `/circle:pr-review` skill looks for `metadata.platform_review: true` in the frontmatter of the skills the host lists. Codex lists only names and file paths, so there the core reads each listed skill file. This skill declares it, along with `platform_markers` (Swift file globs). When any of those globs match a file in the PR diff, this skill is invoked in parallel with the core reviewers. See `plugins/circle/resources/extensibility.md` in the core repo for the full contract.

## License

MIT.
