# Circle for Codex

Circle uses shared Agent Skills in `plugins/circle/`. The `circle-ios` companion has its own Codex manifest and shared `ios-review` skill in `plugin-ios/`.

## Install from a local checkout

```bash
codex plugin marketplace add /path/to/claude-plugin-circle
codex plugin add circle@circle
codex plugin add circle-ios@circle
```

Start a new Codex thread after installation so it discovers the updated skills.

For standalone iOS review, invoke `$circle-ios:ios-review` with a PR number or URL. During Circle PR review, the core workflow can dispatch it when the host exposes the skill's platform metadata or listed skill file and the diff matches its markers.

For its optional dependencies, sandbox permissions and model settings in Codex, see the [circle-ios README](../plugin-ios/README.md).

## Validate and reload during development

```bash
python3 "$HOME/.codex/skills/.system/plugin-creator/scripts/validate_plugin.py" plugins/circle
python3 "$HOME/.codex/skills/.system/plugin-creator/scripts/update_plugin_cachebuster.py" plugins/circle
codex plugin add circle@circle
```

The cachebuster preserves the semantic version while letting Codex reload local changes. Keep both plugin manifests and the versioned Claude marketplace entry on the same public version.
