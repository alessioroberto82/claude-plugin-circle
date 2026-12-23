# Circle

A circle of AI roles that helps you build software — from initial idea through to working code. Each role has a clear purpose, domain, and accountability. You talk to them in plain language, and they handle the rest. Circle supports Claude Code and Codex.

Every role in this circle operates under the same set of principles — written by our founder Joris to capture the Luscii soul. Growth over ego. Iteration over perfection. Impact over activity. No gold-plating. No fear-driven engineering. These aren't slogans — they shape how every role thinks, prioritizes, and communicates with you.

Circle follows holacracy: roles have purposes and accountabilities, not job titles or personas. Authority is distributed — each role acts within its domain without asking permission.

Circle works for everyone on the team: product people, designers, analysts, developers, and documentation writers. No programming knowledge required to get started.

**New to Circle?** Start with the [Getting Started Guide](docs/GETTING-STARTED.md) — it walks you through your first conversation with no technical setup.

## Contents

- [Soul](#soul) — the principles every role loads
- [The Circle](#the-circle) — the 10 holacracy roles
- [Factory Companion](#factory-companion) — run several work items through the line in parallel
- [Orchestrators](#orchestrators) — multi-step workflows
- [Review](#review) — PR review and triage commands
- [Utilities](#utilities) — init, validate, shard, etc.
- [Setup](#setup) — install Circle
- [Codex](#codex) — install and maintain the Codex plugin
- [iOS Companion](#ios-companion) — how to use `circle-ios` for Swift/iOS PRs
- [Dependencies](#dependencies) — optional MCPs and tools
- [Project Knowledge Packs](#project-knowledge-packs) — make Circle understand your project
- [Architecture](#architecture) — zero footprint, role isolation, quality gates, context sharding, MCP
- [Customization](#customization) — per-project config, adding roles and templates
- [Workflows](#workflows) — new feature, bug fix, code review
- [Changelog](#changelog)

## Soul

The team principles live in [`plugins/circle/resources/soul.md`](plugins/circle/resources/soul.md) — every role reads them on every invocation. Growth over ego. Iteration over perfection. Impact over activity. No gold-plating. No fear-driven engineering. To understand the culture behind Circle, start there.

## The Circle

| Command | Role | Accountability |
|---|---|---|
| `/circle:scope` | Scope Clarifier | Gathers requirements, writes user stories, clarifies what you're building |
| `/circle:arch` | Architecture Owner | Plans how software is structured, documents design decisions (ADRs) |
| `/circle:impl` | Implementer | Writes code, reviews implementations |
| `/circle:qa` | Quality Guardian | Plans testing strategy, validates quality |
| `/circle:e2e` | E2E Author | Turns acceptance scenarios into end-to-end tests in the project's E2E suite |
| `/circle:ux` | Experience Designer | Designs user interfaces and user journeys |
| `/circle:refine` | Refiner | Refines requirements into PRDs, prioritizes features |
| `/circle:facilitate` | Facilitator | Plans cycles, coordinates the team |
| `/circle:security` | Security Guardian | Audits security, models threats, checks compliance |
| `/circle:docs` | Documentation Steward | Generates docs from templates |

> **ADR** = Architecture Decision Record — a short document explaining why a technical decision was made.
> **PRD** = Product Requirements Document — describes what a product should do and why.

## Factory Companion

`circle-factory` (Claude Code only) runs several work items through the Circle roles in parallel: a default plan stage (scope → arch → security; conditional refine, opt-in validate-prd, mandatory ux for design links) and a build stage (impl → qa → e2e) in one git worktree per item, with human checkpoints at intake, plan approval and output review. It commits only locally in the worktree and never pushes or opens PRs. See [`plugin-factory/README.md`](plugin-factory/README.md).

```bash
claude plugin install circle-factory@circle
/circle-factory:factory ENG-42 ENG-43
```

## Orchestrators

These run multi-step workflows and stop where a decision is yours.

| Command | What it does |
|---|---|
| `/circle:greenfield` | Runs the roles for you and stops at three points: requirements, plan with security, and result with evidence, before anything is published. It also stops at every failed gate. Base workflow: init → scope → arch → security → impl → qa. Refine is conditional on scope; validate-prd is opt-in. UX is mandatory for a design link; otherwise optional. Facilitate, e2e and retro are optional. `greenfield.checkpoints: every-phase` asks for confirmation after each role. |
| `/circle:cycle` | Interactive cycle planning ceremony — 4-step Shape Up process from shaping review to cycle commitment |

> **Shape Up**: Circle uses [Shape Up](https://basecamp.com/shapeup) for work planning — appetite-based sizing (☕ cappuccino, 🥪 sandwich, 🍲 hutspot) instead of story points, and 4-week cycles instead of sprints.

## Review

| Command | What it does |
|---|---|
| `/circle:pr-review` | Reviews a pull request using 2 parallel agents with confidence scoring, checking against your project's CLAUDE.md conventions |
| `/circle:triage` | Triages incoming PR review comments — decides which to accept, reject, or clarify, then implements fixes |

## Utilities

| Command | What it does |
|---|---|
| `/circle:init` | Sets up Circle for your current project. Run this once per project. Checks for optional tools and offers to install them. |
| `/circle:validate-prd` | Validates PRD quality against 8 structured checks. Use after creating a PRD, before architecture design |
| `/circle:tdd` | Enforces strict red-green-refactor TDD cycle. Write a failing test, make it pass, refactor. Used standalone or as sub-workflow of the Implementer |
| `/circle:shard` | Splits large documents into smaller pieces (called "shards") so roles can work with just the part they need |
| `/circle:skills-discovery` | Discovers and installs third-party skills with security-gated validation |
| `/circle:council` | Pressure-tests a hard decision through 5 analytical lenses, blind critique, and a chairman verdict — for trade-offs with 2+ viable options |
| `/circle` or `circle:status` | Shows project status: what phase you're in, what's been done, and what roles are available. Pass `detailed` for version info and dependency status. |

> **Token** = the unit of text that AI models process. Fewer tokens means faster responses and lower cost.
> **Context sharding** = breaking a large document into focused pieces so each role loads only what it needs.

## Setup

### Claude Code

```bash
# Load Circle for the current session (development/testing)
claude --plugin-dir /path/to/claude-plugin-circle/plugins/circle

# Or install permanently via the marketplace
claude plugin marketplace add /path/to/claude-plugin-circle
claude plugin install circle@circle

# iOS PRs? Add the companion plugin from the same marketplace
claude plugin install circle-ios@circle

# Several work items in parallel? Add the factory companion
claude plugin install circle-factory@circle
```

Use Circle through its slash commands:

```bash
/circle:init              # Set up Circle for this project
/circle:scope             # Start by defining requirements
/circle:greenfield        # Or run the full workflow
```

### Codex

Codex installs the same universal plugin root and Agent Skills used by Claude Code. Its manifest lives at [`plugins/circle/.codex-plugin/plugin.json`](plugins/circle/.codex-plugin/plugin.json), and the repository marketplace exposes it as `circle@circle`.

```bash
codex plugin marketplace add /path/to/claude-plugin-circle
codex plugin add circle@circle
```

Start a new Codex thread after installing or updating the plugin. Ask in natural language for the Circle workflow or role you need, for example:

```text
Use Circle to scope this feature.
Use Circle to run a PR review for the current branch.
Use Circle to show this project's workflow status.
```

Codex selects the relevant Circle skill, such as `circle:scope`, `circle:pr-review`, or `circle:status`. For maintenance and the update workflow, see [Codex setup and maintenance](docs/CODEX.md).

## iOS Companion

`circle-ios` is a companion plugin that adds iOS/Swift expertise to `/circle:pr-review`. It ships in the same marketplace as core Circle.

`circle-ios` is available in both Claude Code and Codex. Circle's PR reviewer can dispatch the companion when its platform metadata is available and the diff matches iOS markers.

### Install

```bash
claude plugin marketplace add alessioroberto82/claude-plugin-circle
claude plugin install circle-ios@circle
```

For Codex, add the repository marketplace as shown in the [Codex section](#codex), then install the companion:

```bash
codex plugin add circle-ios@circle
```

### How to use it

- **Automatic** — run `/circle:pr-review <PR>` in Claude Code or ask Codex to run Circle PR review. When the diff contains iOS markers (`Package.swift`, `*.xcodeproj`, `*.swift`) and the host exposes the skill's metadata or listed skill file, core can dispatch `$circle-ios:ios-review` alongside generic reviewers.
- **Claude Code standalone** — run `/circle-ios:ios-review <PR>` for an iOS-specific review.
- **Codex standalone** — invoke `$circle-ios:ios-review` and provide the PR number or URL.

### Dependencies

All optional — the skill degrades when tools are missing. Core `/circle:init` does **not** scan the companion's manifest, so these must be installed directly:

- **Cupertino MCP** — Apple documentation lookup
- **SwiftUI Expert** — SwiftUI patterns and best practices
- **Swift LSP** — Swift language server
- **Swift Concurrency** — async/await, actors, Sendable
- **Swift Testing Expert** — Swift Testing framework (`#expect`, `#require`)

Full install commands are in [`plugin-ios/README.md`](plugin-ios/README.md) and [`plugin-ios/resources/deps-manifest.yaml`](plugin-ios/resources/deps-manifest.yaml).

### Building your own platform companion

Any plugin can register as a platform-review target via the frontmatter contract in [`plugins/circle/resources/extensibility.md`](plugins/circle/resources/extensibility.md) — declare `metadata.platform_review: true` and a `platform_markers` glob list, and core's dispatcher picks it up on matching PRs.

## Dependencies

All dependencies are **optional** — roles work without them and adapt when tools aren't available. `/circle:init` detects what's installed and offers setup options.

| Dependency | Type | Group | What it adds |
|---|---|---|---|
| Linear | Plugin/MCP | Core | Issue tracking and cycle management for most roles |
| Notion | Plugin/MCP | Extras | Workspace documentation and knowledge management |
| no-mistakes | Binary | Extras | Optional pre-push validation gate |
| ponytail | Plugin | Extras | When the host lists it, impl writes with it and records a `## Lean Check`, qa runs an optional Lean Review, facilitate counts `shortcut:` markers; without it everything runs as before |

**Platform-specific dependencies** ship with companion plugins. For iOS/Swift reviews, install `circle-ios`; its README contains the setup steps. Shared core skills never install integrations automatically. Any plugin can register as a platform-review target through the contract in [`plugins/circle/resources/extensibility.md`](plugins/circle/resources/extensibility.md).

> **MCP** = Model Context Protocol — a way for an AI host to connect to external services.

The integration manifest is at `plugins/circle/resources/deps-manifest.yaml`. Connect integrations through the current host only after user confirmation.

## Project Knowledge Packs

**Make Circle understand your project.** A Knowledge Pack is a set of focused Markdown files in your repo that give Circle roles deep awareness of your project — its architecture, domain vocabulary, build system, and integrations. CLAUDE.md handles coding standards; the Knowledge Pack handles everything else.

```
your-repo/
└── docs/circle/         # or Docs/circle/
    ├── project.md       # Product identity, team, multi-region context
    ├── domain.md        # Domain vocabulary, data models, terminology glossary
    ├── architecture.md  # Layers, DI patterns, navigation, migration boundaries
    ├── build.md         # Build commands, CI pipelines, release process
    ├── integrations.md  # SDKs, APIs, analytics, auth, feature flags
    └── config.yaml      # Template — init copies to ~/.circle/projects/
```

### How it works

1. **Knowledge files live in your repo** — committed, versioned, available to the whole team
2. **`config.yaml` maps files to roles** — each role loads only the slices relevant to its accountability
3. **`/circle:init` finds the config template**, shows it to you and, after your yes, copies it to `~/.circle/projects/<project>/`

A new team member clones the repo, runs `/circle:init`, accepts the config, and Circle knows the project.

### Role-aware injection

Not every role needs every file. The config maps knowledge by concern:

| Role | Loads |
|---|---|
| Scope Clarifier, Refiner | project + domain |
| Architecture Owner | project + domain + architecture + integrations |
| Implementer | project + domain + architecture + build + integrations |
| Quality Guardian | project + domain + architecture + build |
| PR Review | project + architecture + build |
| Security Guardian | project + architecture + integrations |

### Getting started

1. Create `docs/circle/` in your repo with the 5 knowledge files
2. Add a `config.yaml` template with `agents.<role>.context_files` mappings
3. Run `/circle:init` — it shows the config and activates it after your yes
4. Scope, Refiner, Experience Designer, Architecture Owner, Security Guardian, Implementer, Quality Guardian, E2E Author and PR Review now read the files mapped to them

> **Using `docs/bmad/`?** Earlier versions of this guide named that folder, but `/circle:init` does not look there. Rename it to `docs/circle/` and update the paths in `config.yaml`, including any copy in `~/.circle/projects/<project>/`, because init does not overwrite an existing copy.

See [docs/CUSTOMIZATION.md](docs/CUSTOMIZATION.md) for the full Knowledge Pack configuration guide.

---

## Architecture

### Zero Footprint

Circle keeps its own files out of your project repository. All outputs are stored in a separate directory on your machine:

```
~/.circle/projects/<project>/
├── output/
│   ├── scope/        # Requirements
│   ├── arch/         # Architecture, ADRs
│   ├── impl/         # Implementation notes
│   ├── pr-review/    # PR review reports
│   ├── triage/       # Triage learnings
│   ├── qa/           # Test plans, reports
│   ├── e2e/          # E2E coverage reports
│   ├── security/     # Security audits
│   ├── ux/           # UX designs
│   ├── refine/       # PRDs
│   ├── facilitate/   # Cycle plans
│   ├── docs/         # Generated docs
│   ├── sessions/     # Per-session outputs of orchestrated workflows (greenfield keeps them after completion)
│   ├── evidence/     # Test evidence ready to share, per session or ticket
│   ├── council/      # Decision council verdicts (when saved)
│   └── session-state.json
├── shards/           # Context shards
│   ├── requirements/
│   ├── architecture/
│   ├── tasks/
│   └── sessions/     # Per-session shards
├── workspace/        # Temporary working files
└── config.yaml       # Per-project overrides
```

### Role Isolation

Circle delegates independent work through the current host when useful. The shared skills do not require a specific subagent API, model family, or isolation mode.

### Quality Gates

Built-in safety checks prevent the workflow from advancing when something isn't right:

- **PRD Validation Gate** (opt-in): If PRD validation fails, the workflow stops, and goes back to the Refiner for fixes before architecture begins
- **Security Block**: The greenfield orchestrator won't move to implementation if critical security issues are found
- **QA Reject Gate**: If the Quality Guardian rejects the implementation, the workflow stops, and with your go-ahead sends it back to the Implementer for fixes
- **TDD Compliance**: The Quality Guardian verifies commit history follows the `test(red):` → `feat(green):` → `refactor:` pattern. Hard enforcement rejects the work; soft enforcement warns only
- **Simplicity Assessment**: Before coding, the Implementer evaluates the architecture for overcomplication — flagging unnecessary infrastructure, excessive dependencies, and components not traced to MVP stories. Advisory check; the developer decides whether to simplify
- **Coherence & Scope Drift**: The Quality Guardian verifies that implemented features are traced to the PRD when one exists, otherwise scope requirements (scope drift detection) and that the system works as an integrated whole (consistent patterns, no circular dependencies)
- **Completeness Check**: The orchestrator verifies output files exist before moving to the next step

### Context Sharding

Large documents (like a PRD or architecture spec) can be split into small, focused pieces called "shards":

```bash
/circle:shard                    # Split documents into shards
/circle:impl TASK-001           # Implement one task at a time
```

Each invocation loads only the relevant shard (~300 tokens instead of ~5,000), making roles faster and cheaper to run.

### MCP Integration

Roles connect to external services through MCP (Model Context Protocol) when available. If a service isn't set up, roles simply skip those features — nothing breaks.

| MCP Server | Used By | What it provides |
|---|---|---|
| Linear | Most roles | Issue tracking, cycle management |
| Platform-specific tools | Companion plugins (e.g., `circle-ios`) | Platform documentation and framework APIs — registered via the [extensibility contract](plugins/circle/resources/extensibility.md) |

## Customization

See [docs/CUSTOMIZATION.md](docs/CUSTOMIZATION.md) for the full guide.

### Per-Project Config

Create `~/.circle/projects/<project>/config.yaml` to change how roles behave for a specific project:

```yaml
agents:
  arch:
    context_files:
      - docs/ARCHITECTURE.md
    extra_instructions: |
      This project uses a layered architecture with dependency injection.

  impl:
    extra_instructions: |
      Follow project coding standards and existing conventions.
```

### Adding Roles

Drop a `SKILL.md` in `plugins/circle/skills/<name>/`. Auto-discovered.

### Adding Templates

Drop a `.md` in `plugins/circle/resources/templates/docs/` or `software/`.

## Workflows

### New Feature
```
Scope Clarifier → [Refiner] → [PRD Validator] → [Experience Designer] → Architecture Owner → Security → [Facilitator] → Implementer (with TDD) → Quality Guardian → [E2E Author]
```
Steps in brackets are optional. Scope decides whether refine is needed; setup can force or disable it. Validation is opt-in and forces refine. A design link makes the UX check mandatory.

### Bug Fix
```
Implementer (analyze) → Architecture Owner (review) → Implementer (fix) → Quality Guardian (verify)
```

### PR Review
```
Implementer (implement) → Quality Guardian (test) → PR Review (multi-agent PR review) → Triage (handle feedback) → merge
```

## Changelog

Browse [GitHub Releases](https://github.com/alessioroberto82/claude-plugin-circle/releases) or read the [changelog](docs/CHANGELOG.md).

To publish a new Circle release, merge the version bump and its changelog entry into
`main`, then create and push a single `vMAJOR.MINOR.PATCH` tag for that commit.
GitHub Actions checks the version across Claude Code and Codex and publishes the
matching changelog section as the release notes.
