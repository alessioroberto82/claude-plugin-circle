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

See `resources/deps-manifest.yaml` for full install commands.

## How dispatch works

The core `circle` plugin's `/circle:pr-review` skill scans installed plugins for `metadata.platform_review: true` in their frontmatter. This skill declares it, along with `platform_markers` (Swift file globs). When any of those globs match a file in the PR diff, this skill is invoked in parallel with the core reviewers. See `plugins/circle/resources/extensibility.md` in the core repo for the full contract.

## License

MIT.
