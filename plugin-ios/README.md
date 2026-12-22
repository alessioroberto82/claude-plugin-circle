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

## Model and effort

Claude Code runs the review on the skill's own defaults, `sonnet` at `medium` effort. Codex ignores those settings and uses the session's model and reasoning effort: set them with `/model` before you start.

## How dispatch works

The core `circle` plugin's `/circle:pr-review` skill looks for `metadata.platform_review: true` in the frontmatter of the skills the host lists. Codex lists only names and file paths, so there the core reads each listed skill file. This skill declares it, along with `platform_markers` (Swift file globs). When any of those globs match a file in the PR diff, this skill is invoked in parallel with the core reviewers. See `plugins/circle/resources/extensibility.md` in the core repo for the full contract.

## License

MIT.
